from django.shortcuts import render,redirect
from .models import *
from django.contrib import messages
from django.core.mail import EmailMessage
from django.template.loader import render_to_string

def index(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')

def contact(request):
    if request.method=="POST":
        objM=ContactM.objects.create(
        name=request.POST['name'],
        email=request.POST['email'],
        subject=request.POST['subject'],
        message=request.POST['message'],
        )

        mailbody=f"""
Hello,

You have received a new enquiry through the website contact form.

----------------------------------------
CONTACT DETAILS
----------------------------------------

Name    : {objM.name}
Email   : {objM.email}
Subject : {objM.subject}

Message:
{objM.message}

----------------------------------------

Please review the enquiry and respond to the customer at your earliest convenience.

Regards,
Scope India Website
"""

        Email = EmailMessage(
            subject=f"New Contact Enquiry: {objM.subject}",
            body=mailbody,
            from_email=request.POST['email'],
            to=['jerissh321@gmail.com']
        )   
        Email.send()
        
        return redirect("/contact/")
    return render(request,'contact.html')


def registerForm(request):
    if request.method=="POST":
        try:   
            objM=RegisterFormM.objects.create(
            firstname=request.POST['reg_first_name'],
            lastname=request.POST['reg_last_name'],
            gender=request.POST['reg_gender'],
            dateofbirth=request.POST['reg_date_of_birth'],
            email=request.POST['reg_email'],
            phonenumber=request.POST['reg_mobile_number'],
            country=request.POST['reg_country'],
            state=request.POST['reg_state'],
            city=request.POST['reg_city'],
            hobbies=", ".join(request.POST.getlist('reg_hobby')),
            fileupload=request.FILES['reg_profile_pic']
            )
            body=render_to_string('register_email.html',{
                'firstname': objM.firstname,
                'lastname': objM.lastname,
                'gender': objM.gender,
                'dateofbirth': objM.dateofbirth,
                'email': objM.email,
                'phonenumber': objM.phonenumber,
                'country': objM.country,
                'state': objM.state,
                'city': objM.city,
                'hobbies': objM.hobbies,
                'fileupload': objM.fileupload
            })
            Email=EmailMessage(f"Registration Confirmation: {objM.firstname} {objM.lastname}",
                body,
                'jerissh321@gmail.com',[request.POST['reg_email']]
            )
            Email.content_subtype='html'
            Email.send()
            messages.success(request,"You have scuccessfully submitted the registration form. We will contact you soon.")
            return redirect("/registration/")

        except Exception as e:
            print("Error:",e)
            messages.error(request,"Unable to register. Please try again.")
            return render(request,'registration.html')

    return render(request,'registration.html')



