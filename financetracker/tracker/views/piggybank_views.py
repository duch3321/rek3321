from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from decimal import Decimal
from tracker.models import PiggyBank, PiggyBankContribution
from tracker.forms import PiggyBankForm, PiggyBankContributionForm


@login_required
def piggybank_list(request):
    active = PiggyBank.objects.filter(user=request.user, is_completed=False)
    completed = PiggyBank.objects.filter(user=request.user, is_completed=True)
    return render(request, 'tracker/piggybanks/list.html', {'active': active, 'completed': completed})


@login_required
def piggybank_add(request):
    if request.method == 'POST':
        form = PiggyBankForm(request.POST)
        if form.is_valid():
            pb = form.save(commit=False)
            pb.user = request.user
            pb.save()
            messages.success(request, f'Piggy bank "{pb.name}" created! 🐷')
            return redirect('piggybank_detail', pk=pb.pk)
    else:
        form = PiggyBankForm()
    return render(request, 'tracker/piggybanks/form.html', {'form': form, 'action': 'Create'})


@login_required
def piggybank_detail(request, pk):
    pb = get_object_or_404(PiggyBank, pk=pk, user=request.user)
    contributions = pb.contributions.all()[:20]
    contrib_form = PiggyBankContributionForm(initial={'type': 'deposit'})
    return render(request, 'tracker/piggybanks/detail.html', {
        'pb': pb,
        'contributions': contributions,
        'contrib_form': contrib_form,
    })


@login_required
def piggybank_edit(request, pk):
    pb = get_object_or_404(PiggyBank, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PiggyBankForm(request.POST, instance=pb)
        if form.is_valid():
            form.save()
            messages.success(request, 'Piggy bank updated! ✅')
            return redirect('piggybank_detail', pk=pb.pk)
    else:
        form = PiggyBankForm(instance=pb)
    return render(request, 'tracker/piggybanks/form.html', {'form': form, 'action': 'Edit', 'pb': pb})


@login_required
def piggybank_delete(request, pk):
    pb = get_object_or_404(PiggyBank, pk=pk, user=request.user)
    if request.method == 'POST':
        pb.delete()
        messages.success(request, f'"{pb.name}" deleted.')
        return redirect('piggybank_list')
    return render(request, 'tracker/transactions/confirm_delete.html', {'object': pb, 'type': 'piggy bank'})


@login_required
def piggybank_contribute(request, pk):
    pb = get_object_or_404(PiggyBank, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PiggyBankContributionForm(request.POST)
        if form.is_valid():
            contrib = form.save(commit=False)
            contrib.piggy_bank = pb

            if contrib.type == 'deposit':
                pb.current_amount += contrib.amount
            else:  # withdraw
                if contrib.amount > pb.current_amount:
                    messages.error(request, f'Cannot withdraw more than current savings (${pb.current_amount}).')
                    return redirect('piggybank_detail', pk=pb.pk)
                pb.current_amount -= contrib.amount

            if pb.current_amount >= pb.goal_amount:
                pb.is_completed = True
                messages.success(request, f'🎉 Congratulations! You reached your goal for "{pb.name}"!')

            contrib.save()
            pb.save()
            messages.success(request, f'${contrib.amount} {"added to" if contrib.type == "deposit" else "withdrawn from"} "{pb.name}"!')
        else:
            messages.error(request, 'Invalid amount.')
    return redirect('piggybank_detail', pk=pb.pk)

