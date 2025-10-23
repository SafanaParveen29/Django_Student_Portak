from django.shortcuts import render,redirect
from django.contrib import messages
from .models import*
from django.db.models import Q
import re
from django.template.loader import render_to_string
from django.utils.text import slugify
from django.http import HttpResponse
from xhtml2pdf import pisa
import io
import qrcode
from io import BytesIO
from PIL import Image
import base64
import cv2
from pyzbar.pyzbar import decode
import webbrowser
from django.http import JsonResponse

def home(request):
    return render(request, 'home.html')

def dashboard(request):
    return render(request, 'dashboard.html')

def user_login(request):
    if request.method == 'POST':
        RollNo = request.POST.get('RollNo')
        password = request.POST.get('password')
        try:
            student = Student.objects.get(RollNo=RollNo, studentPassword=password)            
            request.session['RollNo'] = student.RollNo
            request.session['user_id'] = student.id
            return redirect('dashboard')             
        except Student.DoesNotExist:
            messages.error(request, 'Invalid RollNo or password.')
            return render(request, 'login.html')
    elif 'RollNo' in request.session:
        return redirect('dashboard')  # Redirect if the user is already logged in
    else:
        return render(request, 'login.html',{'type':'student'})

def user_logout(request):
    if 'RollNo' in request.session:
        del request.session['RollNo']
    return redirect('user_login')

def staff_login(request):
    if request.method == 'POST':
        staffId = request.POST.get('RollNo')
        password = request.POST.get('password')
        student = staff.objects.get(staffId=staffId, password=password)   
        if student:         
            request.session['staffId'] = student.staffId
            request.session['staffId'] = student.id
            return redirect('dashboard')             
        else:
            messages.error(request, 'Invalid staff Id or password.')
            return render(request, 'login.html')
    elif 'staffId' in request.session:
        return redirect('dashboard')  # Redirect if the user is already logged in
    else:
        return render(request, 'login.html',{'type':'staff'})

def staff_logout(request):
    if 'staffId' in request.session:
        del request.session['staffId']
    return redirect('staff_login')

def edit_users(request):
    user_id=request.session['user_id']    
    useredit=Student.objects.get(id=int(user_id))
    password = useredit.ConfirmPassword
    if request.method == 'POST':
        OldPassword = request.POST.get("OldPassword")        
        if OldPassword != password:
            messages.error(request, 'Invalid old Password! Please Try Again')
        else:
            FirstName = request.POST.get("FirstName")
            LastName = request.POST.get("LastName")
            RollNo = request.POST.get("RollNo")
            Department = request.POST.get("Department")
            Year = request.POST.get("Year")
            PhoneNumber = request.POST.get("PhoneNumber")
            studentEmail = request.POST.get("studentEmail")
            studentPassword = request.POST.get("studentPassword")
            ConfirmPassword = request.POST.get("ConfirmPassword")            
            if studentPassword == ConfirmPassword:
                useredit.FirstName = FirstName
                useredit.LastName = LastName
                useredit.RollNo = RollNo
                useredit.Department = Department
                useredit.Year = Year                
                useredit.PhoneNumber = PhoneNumber
                useredit.studentEmail = studentEmail
                useredit.studentPassword = studentPassword
                useredit.ConfirmPassword = ConfirmPassword
                useredit.save()
                messages.success(request, "User profile has been updated successfully! Please to continue shopping")
                return redirect('user_logout')
            else:
                messages.error(request, "The password and confirmation do not match")
    return render(request, 'profil.html', {'useredit': useredit})

def credit(request):
    user_id = request.session.get('user_id')
    if user_id:
        uid = Student.objects.get(id=int(user_id))
        cre = Course.objects.filter(student=uid)
        s = Semester.objects.all()
        semester_data = []
        allCredit=0

        for semester in s:
            courses = Course.objects.filter(student=uid, semester=semester)            
            total_credits = sum(int(course.credit) for course in courses if int(course.credit) >= 3 and course.result == 'Pass')
            semester_data.append({'semester': semester, 'courses': courses, 'total_credits': total_credits})

        for j in cre:
            if j.result == 'Pass':
                allCredit += int(j.credit)

        context = {'semester_data': semester_data,'allCredit':allCredit}
        return render(request, 'credit.html', context)
    else:      
        messages.success(request,'User not logged in or does not exist')  
        return redirect('user_login')

def addcredit(request):
    user_id = request.session.get('user_id')
    if user_id:
        uid = Student.objects.get(id=int(user_id))    
        s = Semester.objects.all()
        c = Course.objects.all()
        sub = Subject.objects.all()
        context = {
            's':s,
            'c':c,
            'sub':sub,
            'status':Course.STATUS_CHOICES,
            'fee':Course.FEE_CHOICES
        }
        if request.method == "POST":
            seme = request.POST.get('seme')
            subj = request.POST.get('subj')
            attendance = request.POST.get('attendance')
            credit = request.POST.get('credit')
            Result = request.POST.get('Result')
            fee = request.POST.get('fee')
            if Course.objects.filter(subject=subj).exists() == True:
                messages.error(request,"Sorry this subject is already resister")
                return redirect('addcredit')
            else:
                stue = Student.objects.get(id=stue)
                subj = Subject.objects.get(id=subj)
                seme = Semester.objects.get(id=seme)
                cou = Course.objects.create(student = uid,subject = subj,semester = seme,
                    attenance = float(attendance),credit = credit,result = Result,fee = fee)
                if cou:
                    messages.success(request,"Students Credits updated successfully")
                    return redirect('credit')
        return render(request,'addcredit.html',context)
    else:      
        messages.success(request,'User not logged in or does not exist')  
        return redirect('user_login')
    
def vcredit(request):
    cou = Course.objects.all()
    context = {
        'cou': cou
    }
    return render(request, 'vcredit.html', context)

def addsub(request):
    s = Semester.objects.all() 
    if request.method=="POST":
        code = request.POST.get('code')
        name = request.POST.get('name')
        sem = request.POST.get('sem')
        seme = Semester.objects.get(id=sem)
        sub = Subject.objects.create(semester=seme,courseCode=code,courseTitle=name)
        if sub:
            messages.success(request,'Subject has been added Successfully')
            return redirect('vsub')
    return render(request,'addsub.html',{'s':s})

def vsub(request):
    sub = Subject.objects.all().order_by('-id')
    context = {'sub': sub}
    return render(request, 'vsub.html', context)

def addexam(request):
    sub = Subject.objects.all()
    context = {
        'sub': sub
    }
    if request.method == 'POST':
        subj = request.POST.get('subj')
        date = request.POST.get('date')
        sub = Subject.objects.get(id = subj)
        exam = Exam.objects.create(subject = sub ,Date = date)
        if exam:
            messages.success(request,"Exam added Successfully!!!")
            return redirect('addexam')
    return render(request, 'addexam.html', context)

def vexam(request):
    exa = Exam.objects.all()
    context={'exa':exa}
    return render(request,'vexam.html',context)

def verify(request):
    user_id = request.session.get('user_id')
    if user_id:
        uid = Student.objects.get(id=int(user_id))
        cou = Course.objects.filter(student=uid)
        conditions_passed = True
        for i in cou:
            if int(i.attenance) < 75 or i.fee != 'Paid':
                conditions_passed = False
                break
        if conditions_passed:
            messages.success(request,'Your hallticket')
            return redirect('qr_code_view')
        else:
            messages.success(request,'your attendance must be higher than 75% or you have not pay the course fees')                                
            return redirect('dashboard')
    else:      
        messages.success(request,'User not logged in or does not exist')  
        return redirect('user_login')
  
def hallticket(request):
    user_id = request.session.get('user_id')
    if user_id:
        uid = Student.objects.get(id=int(user_id))        
        exa = Exam.objects.all()
        cou = Course.objects.filter(student=uid)
        conditions_passed = True
        context={
            'exa':exa,
            'uid':uid
        }
        for i in cou:
            if int(i.attenance) < 75 or i.fee != 'Paid':
                conditions_passed = False
                break
        if conditions_passed:
            return render(request,'hallticket.html',context)
        else:
            messages.error(request,'Invalid QR')                                
            return redirect('dashboard')       
    else:      
        messages.success(request,'User not logged in or does not exist')  
        return redirect('user_login')

def qr_code_view(request):
    redirect_url = "http://127.0.0.1:8000/hallticket/"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(redirect_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_image_base64 = base64.b64encode(buffer.getvalue()).decode()

    return render(request, 'qr_code.html', {'qr_image_base64': qr_image_base64})
    
def qr_code_scan(request):
    cap = cv2.VideoCapture(0)
    data = None
    while True:
        ret, frame = cap.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        decoded_objects = decode(gray)
        if decoded_objects:
            data = decoded_objects[0].data.decode('utf-8')
            print('QR Code Data:', data)
            break  
        cv2.imshow('QR Scanner', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    if decoded_objects:
        data = decoded_objects[0].data.decode('utf-8')
        print('QR Code Data:', data)
        if data == "http://127.0.0.1:8000/hallticket/" :
            return redirect('hallticket')
        else:
            messages.error(request,'Invalid QR')                                
            return redirect('dashboard')
    return render(request, 'qr_code_scan.html')


'''def hallticket(request):
    user_id = request.session.get('user_id')
    if user_id:
        uid = Student.objects.get(id=int(user_id))
        exa = Exam.objects.all()
        exam = []
        context={
            'exa':exa,
            'uid':uid
            }
        RollNo = uid.RollNo
        Name = uid.FirstName +" " + uid.LastName
        Department = uid.Department
        Year = uid.Year
        for j in exa:
            exam.append({'date': j.Date})
    # Render the hall ticket template with the data
    hall_ticket_content = render_to_string('hallticketdownload.html', {
        'RollNo': RollNo,
        'Name':Name,
        'Department':Department,
        'Year':Year, 
        'exam':exam       
    })

    pdf_file = io.BytesIO()
    pisa.CreatePDF(hall_ticket_content, dest=pdf_file)

    # Set the response content type to PDF
    response = HttpResponse(pdf_file.getvalue(), content_type='application/pdf')
    # Set the filename in the Content-Disposition header
    response['Content-Disposition'] = 'attachment; filename="hall_ticket.pdf"'

    # return render(request,'hallticket.html',context)

    return response
    '''




