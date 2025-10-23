from django.db import models

class Student(models.Model):
    RollNo = models.CharField(max_length=10, unique=True)
    FirstName = models.CharField(max_length=50)
    LastName = models.CharField(max_length=50, blank=True) 
    Department = models.CharField(max_length=50,null=True,blank=True)
    Year = models.CharField(max_length=6,null=True, blank=True)
    PhoneNumber = models.CharField(max_length=10)
    studentEmail = models.EmailField()
    studentPassword = models.CharField(max_length=50)
    ConfirmPassword = models.CharField(max_length=50)
    
    def __str__(self):
        return self.RollNo

class Semester(models.Model):
    sem = models.CharField(max_length=50)
    def __str__(self):
        return self.sem

class Subject(models.Model):
    semester = models.ForeignKey(Semester,on_delete=models.CASCADE)
    courseCode = models.CharField(max_length=20,unique=True)
    courseTitle = models.CharField(max_length=100,unique=True)
    def __str__(self):
        return f"{self.courseTitle} ({self.semester})"

class Course(models.Model):
    STATUS_CHOICES = [
        ('Pending','Pending'),
        ('Pass', 'Pass'),
        ('RA', 'RA'),        
    ]
    FEE_CHOICES = [
        ('Pending','Pending'),
        ('Paid', 'Paid'),
        ('Not Paid', 'Not Paid'),        
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester,on_delete=models.CASCADE)    
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    attenance = models.IntegerField()
    credit = models.CharField(max_length=5)
    result = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    fee = models.CharField(max_length=20, choices=FEE_CHOICES, default='Pending')
    
    def __str__(self):
        return f'{self.student.FirstName}-{self.subject.courseTitle}'

class staff(models.Model):
    staffId = models.CharField(max_length=10)
    sName = models.CharField(max_length=50)
    Designation = models.CharField(max_length=50)
    Department = models.CharField(max_length=50)
    Email = models.EmailField()
    Number = models.CharField(max_length=10)
    password = models.CharField(max_length=50)

    def __str__(self):
        return self.sName

class Exam(models.Model):
   subject = models.ForeignKey(Subject,on_delete=models.SET_NULL,null=True,blank=True)
   Date = models.DateTimeField("Exam Date")
   def __str__(self):
    return str(self.subject.courseTitle)
    
    