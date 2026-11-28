from django.shortcuts import render,redirect,get_object_or_404
from .forms import MatrimonialProfileForm
from .models import MatrimonialProfile
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


# Create your views here.

@login_required
def create_profile(request):
    profile = MatrimonialProfile.objects.filter(user = request.user).first()
    if profile:
        return redirect('updateprofile')

    if request.method == 'POST':
        form = MatrimonialProfileForm(request.POST)
        if form.is_valid():
            matrimonial_profile = form.save(commit=False)
            matrimonial_profile.user = request.user 
            matrimonial_profile.save()
            return redirect('home')
    else:
        form = MatrimonialProfileForm()
    return render(request,'create_profile.html',{'form':form})


@login_required
def updateprofile(request):
    profile = get_object_or_404(MatrimonialProfile, user=request.user)
    if request.method == 'POST':
        form = MatrimonialProfileForm(request.POST,instance=profile)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = MatrimonialProfileForm(instance=profile)
    return render(request,'updateprofile.html',{'form':form})

@login_required
@require_POST
def toggle_profile_visibility(request):
    profile = get_object_or_404(MatrimonialProfile, user=request.user)
    action = request.POST.get('action')

    if action == 'activate':
        profile.is_active = True
    elif action == 'deactivate':
        profile.is_active = False
    else:
        profile.is_active = not profile.is_active

    profile.save(update_fields=['is_active'])

    if profile.is_active:
        messages.success(request, 'Your profile is now visible')
    else:
        messages.success(request, 'Your profile is now hidden')

    return redirect('profile')