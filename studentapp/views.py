import hashlib
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render,redirect
from .models import *
from django.utils.dateparse import parse_date
from myapp.models import RegisterFormM
from django.contrib import messages
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
import hashlib
import random

def password_encrypt(password):
    return hashlib.md5(password.encode()).hexdigest()

def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password =password_encrypt(request.POST['password'])
        rememberme=request.POST.get('remember')
        details=RegisterFormM.objects.get(email=email)
        name=details.firstname

        user=authenticate(request, username=email, password=password)
        if user is not None:
            auth_login(request, user)
            request.session['user_email'] = email
            request.session['user_password'] = password
            request.session['user_name'] = name

            if rememberme == 'yes':
                request.session.set_expiry(1209600)  # 2 weeks
            else:
                request.session.set_expiry(0)  # Session expires on browser close

            return redirect('/dashboard/')

        else:
            messages.error(request, 'Invalid email or password, If you are not registered, please register first.')
            return redirect('/login/')
    #     try:
    #         user = RegisterFormM.objects.get(email=email, password=password)
    #         # Store user information in session
    #         request.session['user_email'] = user.email
    #         request.session['user_password'] = user.password
    #         return redirect('/dashboard/')  # Redirect to a dashboard or home page after successful login
    #     except RegisterFormM.DoesNotExist:
    #         messages.error(request, 'Invalid email or password, If you are not registered, please register first.')
    #         return redirect('/login/')
    return render(request,'login.html')



def register(request):
    

    # ---------------- SEND OTP ----------------
    if request.method == "POST" and request.POST.get("action") == "send_otp":

        name = request.POST["name"]
        email = request.POST["email"]

        # Check email already exists
        if RegisterFormM.objects.filter(email=email,password__isnull=False).exists():
            return render(request, "register.html", {
                "error": "Email already registered!"
            })

        if not RegisterFormM.objects.filter(email=email).exists():
                    return render(request, "registration.html", {
                        "error": "You Are Not Registered!"
                    })

        

        # Generate OTP
        otp = random.randint(100000, 999999)

        # Save data temporarily in session
        request.session["name"] = name
        request.session["email"] = email
        request.session["otp"] = str(otp)

        # Send OTP
        EmailMessage(
            "Student Registration OTP",
            f"Hello {name},\n\nYour OTP is: {otp}\n\nThank you.",
            "jerissh321@gmail.com",
            [email]
        ).send()

        return render(request, "register.html", {
            "otp_sent": True,
            "name": name,
            "email": email
        })


    # ---------------- VERIFY OTP ----------------
    if request.method == "POST" and request.POST.get("action") == "verify_otp":

        entered_otp = request.POST["otp"]

        user_email = RegisterFormM.objects.get(email=request.session.get("email"))

        if entered_otp == request.session.get("otp") and request.session.get("email") == user_email.email:

            return render(request, "register.html", {
                "otp_verified": True
            })

        else:

            return render(request, "register.html", {
                "otp_sent": True,
                "otp_error": "Wrong OTP!"
            })


    # ---------------- CREATE PASSWORD ----------------
    if request.method == "POST" and request.POST.get("action") == "create_password":

        password = request.POST["password"]
        confirm_password = request.POST["confirm_password"]

        if password != confirm_password:

            return render(request, "register.html", {
                "otp_verified": True,
                "password_error": "Passwords do not match!"
            })

        email = request.session.get("email")

        RegisterFormM.objects.filter(email=email).update(
            password=password_encrypt(password),
            is_verified=True
        )
        User.objects.create_user(username=email, email=email, password=password_encrypt(password))


        request.session.flush()

        return render(request, "login.html", {
            "success": "Registration completed successfully!"
        })



    return render(request, "register.html")





def forgot_password(request):

    # ---------------- SEND OTP ----------------

    if request.method == "POST" and request.POST.get("action") == "send_otp":

        email = request.POST["email"]

        # Check email
        if not RegisterFormM.objects.filter(email=email, password__isnull=False).exists():

            return render(request, "forgot_password.html", {
                "error": "Email is not registered!"
            })
    
        # Generate OTP
        otp = random.randint(100000, 999999)

        # Save email and OTP in session
        request.session["forgot_email"] = email
        request.session["forgot_otp"] = str(otp)

        # Send OTP
        EmailMessage(
            "Password Reset OTP",
            f"""Hello,

Your OTP for resetting your password is:

{otp}

Please enter this OTP on the password reset page.

Thank you.
""",
            "jerissh321@gmail.com",
            [email]
        ).send()

        return render(request, "forgot_password.html", {
            "otp_sent": True,
            "email": email
        })


    # ---------------- VERIFY OTP ----------------

    if request.method == "POST" and request.POST.get("action") == "verify_otp":

        entered_otp = request.POST["otp"]

        saved_otp = request.session.get("forgot_otp")

        if entered_otp == saved_otp:

            request.session["forgot_verified"] = True

            return render(request, "forgot_password.html", {
                "otp_verified": True
            })

        else:

            return render(request, "forgot_password.html", {
                "otp_sent": True,
                "otp_error": "Wrong OTP!"
            })


    # ---------------- RESET PASSWORD ----------------

    if request.method == "POST" and request.POST.get("action") == "reset_password":

        password = request.POST["password"]
        confirm_password = request.POST["confirm_password"]

        if password != confirm_password:

            return render(request, "forgot_password.html", {
                "otp_verified": True,
                "password_error": "Passwords do not match!"
            })

        email = request.session.get("forgot_email")

        # Find student
        student = RegisterFormM.objects.get(email=email)

        # Save new password
        student.password = password_encrypt(password)
        student.save()

        # Clear session
        request.session.flush()

        return render(request, "forgot_password.html", {
            "success": True
        })


    return render(request, "forgot_password.html")


@login_required
def dashboard(request):

    # 1. Check student login session
    email = request.session.get('user_email')

    # 2. Get logged-in student's record
    student = RegisterFormM.objects.get(email=email)


    # 3. Get currently picked course names
    picked_course_names = [
        name.strip()
        for name in (student.pickedcourses or '').split(',')
        if name.strip()
    ]

    # 4. Handle course signup
    if request.method == 'POST':
        course_id = request.POST.get('course_id')

        if course_id:
            course = get_object_or_404(
                CourseM,
                pk=course_id
            )

            # Refresh the student's saved course list
            picked_course_names = [
                name.strip()
                for name in (student.pickedcourses or '').split(',')
                if name.strip()
            ]

            if course.name not in picked_course_names:
                picked_course_names.append(course.name)

                student.pickedcourses = ','.join(
                    picked_course_names
                )
                student.save(update_fields=['pickedcourses'])

                messages.success(
                    request,
                    f'{course.name} added to your picked courses.'
                )
            else:
                messages.info(
                    request,
                    'You have already picked this course.'
                )

            return redirect('/dashboard/?section=picked')

    # 5. Fetch courses from database
    all_courses = CourseM.objects.all().order_by('name')

    # 6. Fetch courses picked by this student
    pickedcourses = CourseM.objects.filter(
        name__in=picked_course_names
    ).order_by('name')

    # 7. Send data to dashboard.html
    context = {
        'student': student,
        'courses': all_courses,
        'overview_courses': all_courses[:2],
        'available_count': all_courses.count(),
        'pickedcourses': pickedcourses,
        'picked_course_names': picked_course_names,
        'picked_count': pickedcourses.count(),
        'section': request.GET.get('section', 'overview'),
    }

    return render(request, 'dashboard.html', context)

def profile(request):
    email = request.session.get('user_email')
    student = RegisterFormM.objects.get(email=email)

    if request.method == 'POST':
        student.firstname = request.POST.get('firstname', student.firstname)
        student.lastname = request.POST.get('lastname', student.lastname)
        student.gender = request.POST.get('gender', student.gender)
        student.dateofbirth = parse_date(request.POST.get('dateofbirth', student.dateofbirth)) 
        student.phonenumber = request.POST.get('phonenumber', student.phonenumber)
        student.country = request.POST.get('country', student.country)
        student.state = request.POST.get('state', student.state)
        student.city = request.POST.get('city', student.city)
        student.hobbies = request.POST.get('hobbies', student.hobbies)
        student.save()

        messages.success(request, 'Profile updated successfully.')
        return redirect('/dashboard/?section=profile/')

    context = {
        'student': student,
    }
    return render(request, 'profile.html', context)

def changepass(request):
    email = request.session.get('user_email')
    student = RegisterFormM.objects.get(email=email)

    if request.method == 'POST':
        current_password = password_encrypt(request.POST.get('current_password'))
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if current_password != student.password:
            messages.error(request, 'Current password is incorrect.')
            return redirect('/dashboard/?section=password')

        if new_password != confirm_password:
            messages.error(request, 'New passwords do not match.')
            return redirect('/dashboard/?section=password')

        student.password = password_encrypt(new_password)
        student.save()

        messages.success(request, 'Password changed successfully.')
        return redirect('/dashboard/?section=password')

    context = {
        'student': student,
    }
    return render(request, 'changepass.html', context)

def logout(request):
    request.session.flush()
    return redirect('/login/')





