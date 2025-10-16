import csv
from django.shortcuts import render, redirect
from django.http import HttpResponse, response
from .forms import OptINforms, file_upload
from .models import *
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test
import os
import pandas as pd
import pyodbc
from django.conf import settings

def is_user_authenticated(user):
    return user.is_authenticated

def index(request):
    if request.user.is_authenticated:
        userdata=User.objects.filter(id=request.user.id).values('username')
        print(userdata)
    else:
        userdata=None
        print("User not logged in")
    return render(request, 'consent_management_landing.html', {"userdata":userdata})

def userlogin(request):
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        user=authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('Add_OPTIN')
        else:
            messages='Enter valid User Name and Password'
            return render(request, 'login.html', {'message':messages})
    return render(request, 'login.html')

@user_passes_test(is_user_authenticated, login_url='userlogin')
def user_logout(request):
    logout(request)
    return redirect('userlogin')


@user_passes_test(is_user_authenticated, login_url='userlogin')
def optin_createPage(request):
    headerFooter=HeaderFooter.objects.all()
    return render(request, 'CreateOptin.html', {'headerFooter':headerFooter})



@user_passes_test(is_user_authenticated, login_url='userlogin')
def Add_OPTIN(request):
    if request.method == 'POST':
        #fm = OptINforms(request.POST, request.FILES)
        try:
            user=request.user
            name=request.POST.get('name')
            number=request.POST.get('number')
            email=request.POST.get('email')
            date=request.POST.get('date')
            headerfooter=request.POST.get('header_footer')
            HeaderFooters=HeaderFooter.objects.get(id=headerfooter)
            user_credit=User_account.objects.filter(user=request.user).values('credit')
            if user_credit.exists() and user_credit.first()['credit'] >0:
                fm=OptIN(user=user, name=name, number=number, email=email, data=date, HeaderFooter=HeaderFooters)
                fm.save()
                user_account=User_account.objects.get(user=user)
                user_account.credit -=1
                user_account.save()
                optIn = OptIN.objects.filter(user=request.user)
                headerFooter=HeaderFooter.objects.all()
                return render(request, 'index.html', {"optIn": optIn, 'headerFooter':headerFooter})  # Replace 'success-url' with your actual success URL
            else:
                optIn = OptIN.objects.filter(user=request.user)
                headerFooter = HeaderFooter.objects.all()
                error_message = "You don't have enough credit to perform this action."
                return render(request, 'index.html', {"optIn": optIn, 'headerFooter': headerFooter, 'error': error_message})
        except:
            error='All Form Fields are requered Please fill the from before submiting'
            return render(request, 'index.html', {"error": error})
        
    optIn = OptIN.objects.filter(user=request.user )
    headerFooter=HeaderFooter.objects.all()
    return render(request, 'index.html', {"optIn": optIn, 'headerFooter':headerFooter})

#delete optin
@user_passes_test(is_user_authenticated, login_url='userlogin')
def delete_optin(request, id):
    opt=OptIN.objects.get(id=id)
    opt.delete()
    return redirect('Add_OPTIN')

@user_passes_test(is_user_authenticated, login_url='userlogin')
def headerfooter(request):
    if request.method=="POST":
        name=request.POST.get('name')
        header=request.FILES.get('header')
        footer=request.FILES.get('footer')
        headerfooter=HeaderFooter(name=name, header=header, footer=footer)
        headerfooter.save()
        headers=HeaderFooter.objects.filter(user=request.user)
        return render(request, 'headerfooter.html',{"message":"header Footer added successfuly","headerFooter":headers })
    headers=HeaderFooter.objects.filter(user=request.user)
    return render(request, 'headerfooter.html',{"headerFooter":headers})

@user_passes_test(is_user_authenticated, login_url='userlogin')
def upload_csv(request):
    if request.method=="POST":
        user=request.user
        csvfile=request.FILES['file']
        header_footer=request.POST.get('header_footer')
        headerfooter=HeaderFooter.objects.get(id=header_footer)
        try:
            decoded_file = csvfile.read().decode('utf-8').splitlines()
            csv_reader=csv.DictReader(decoded_file)
            row=list(csv_reader)
            count=len(row)
            print(count)
            credit=User_account.objects.filter(user=request.user).values('credit')
            if credit.exists() and credit.first()['credit'] >= count:
                for row in row :
                    optin_data={
                        'user':user,
                        'name':row['Name'],
                        'number':int(row['Number']),
                        'email':row['Email'],
                        'data':row['Date'],
                        'HeaderFooter':headerfooter
                    }
                    OptIN.objects.create(**optin_data)
            else:
                optIn = OptIN.objects.filter(user=request.user)
                headerFooter = HeaderFooter.objects.all()
                error_message = "You don't have enough credit to perform this action."
                return render(request, 'index.html', {"optIn": optIn, 'headerFooter': headerFooter, 'error': error_message})

            user_account=User_account.objects.get(user=request.user)
            user_account.credit -=count
            user_account.save()

            messages.success(request, 'CSV file uploaded successfully.')
            return redirect('messages')  # Redirect to a success page
        except Exception as e:
            messages.error(request, f'Error uploading CSV file: {e}')

    headerFooter = HeaderFooter.objects.all()
    optIn = OptIN.objects.filter(user=request.user)
    return render(request, 'index.html', {'messages': messages.get_messages(request), 'headerFooter': headerFooter, 'optIn':optIn})


@user_passes_test(is_user_authenticated, login_url='userlogin')
def dlt_all(request):
    all_optin=OptIN.objects.filter(user=request.user)
    all_optin.delete()
    return redirect('Add_OPTIN')


@user_passes_test(is_user_authenticated, login_url='userlogin')
def user_profile(request):
    user=request.user
    credits=User_account.objects.filter(user=user)
    return render(request, 'user_profile.html', {'user':user, 'credits':credits})


#DND filter 
def filter_no(mob_numbers, connection, cursor):
    cursor.fast_executemany=True
    cursor.executemany("INSERT INTO #TempNumbers (dndNo) VALUES(?)",[(num,) for num in mob_numbers])
    connection.commit()
    query ="""
    SELECT tblDND.dndNo
    FROM tblDND
    INNER JOIN #TempNumbers ON tblDND.dndNo = #TempNumbers.dndNo
    """
    cursor.execute(query)
    result_set = cursor.fetchall()
    cursor.execute("TRUNCATE TABLE #TempNumbers")
    connection.commit()
    print("filtering data")
    return {num[0] for num in result_set}


# def save_file(dnd_no, non_dnd, output_formate, request):
#     print('saving files')
#     user=request.user.username
#     # Define the directory path for saving files
#     media_path = os.path.join(settings.MEDIA_ROOT, f"dnd_files/{user}")
#     os.makedirs(media_path, exist_ok=True)
#     if output_formate=="csv":
#         pd.DataFrame(dnd_no).to_csv(os.path.join(media_path,f"DND_numbers_{user}.csv"), index=False, header=False)
#         pd.DataFrame(non_dnd).to_csv(os.path.join(media_path,f"NON_DND_numbers_{user}.csv"), index=False, header=False)
#     else:
#         with open(os.path.join(media_path,f"DND_Numbers_{user}.txt"), "w") as file:
#             file.write("\n".join(dnd_no)+"\n")
#         with open(os.path.join(media_path,f"NON_DND_Numbers_{user}.txt"),"w") as file:
#             file.write("\n".join(non_dnd)+"\n")

#saving dnd and non dnd data in to files 
def save_file(dnd_no, non_dnd, output_formate, request):
    print('Saving files...')
    user = request.user
    # Define the directory path for saving files
    media_path = os.path.join(settings.MEDIA_ROOT, f"dnd_files/{user.username}")
    os.makedirs(media_path, exist_ok=True)  # Ensure directory exists

    dnd_file_path = None
    non_dnd_file_path = None

    if output_formate == "csv":
        dnd_file_path = os.path.join(media_path, f"DND_numbers_{user.username}.csv")
        non_dnd_file_path = os.path.join(media_path, f"NON_DND_numbers_{user.username}.csv")

        pd.DataFrame(dnd_no).to_csv(dnd_file_path, index=False, header=False)
        pd.DataFrame(non_dnd).to_csv(non_dnd_file_path, index=False, header=False)
    else:
        dnd_file_path = os.path.join(media_path, f"DND_Numbers_{user.username}.txt")
        non_dnd_file_path = os.path.join(media_path, f"NON_DND_Numbers_{user.username}.txt")

        with open(dnd_file_path, "w") as file:
            file.write("\n".join(dnd_no) + "\n")

        with open(non_dnd_file_path, "w") as file:
            file.write("\n".join(non_dnd) + "\n")

    # Save file information in the database
    dnd_file = DNDFile.objects.create(
                user=user,
                dnd_file=f"dnd_files/{user.username}/DND_numbers_{user.username}.{output_formate}",
                non_dnd_file=f"dnd_files/{user.username}/NON_DND_numbers_{user.username}.{output_formate}"
            )
    
    print(f"Files saved successfully: {dnd_file}")
    return dnd_file  # Return the save

#prosecc the dnd file and file number from dnd data base
def DND_filter(file, output_formate, request):
    dnd_no=[]
    non_dnd=[]
    conn_string =os.getenv('DATABASE_URL')
    try:
        connection=pyodbc.connect(conn_string)
        cursor=connection.cursor()
    except pyodbc.Error as ex:
        sqlstate = ex.args[0]
    cursor.execute("CREATE TABLE #TempNumbers (dndNo VARCHAR(15))")
    data=pd.read_csv(file, chunksize=100000, header=None, dtype=str)
    print("start")
    for chunk in data:
        mob_numbers={num for num in chunk[0].astype(str) if len(num)<=15}
        db_no=filter_no(mob_numbers, connection, cursor)
        dnd_no.extend(mob_numbers & db_no)
        non_dnd.extend(mob_numbers - db_no )
    #calling save file function to save dnd and nondnd data file 
    response=save_file(dnd_no, non_dnd, output_formate, request)
   
    dnd_no.clear()
    non_dnd.clear()

    cursor.execute("DROP TABLE #TempNumbers")
    connection.commit()
    cursor.close()
    connection.close()

#get request to filter DND data
@user_passes_test(is_user_authenticated, login_url='userlogin')
def dnd_data_filter(request):
    print("dnd_data_filter called")

    if request.method == "POST":
        form = file_upload(request.POST, request.FILES)

        if form.is_valid():
            file = request.FILES["file"]
            output_format = request.POST["output_format"]
            file_name = file.name

            if file_name.endswith('.txt'):
                count = sum(1 for line in file if line.strip())
                file.seek(0)  # Reset file pointer for further use
                # Fetch user credit
                credit = DND_credit.objects.filter(user_name=request.user).values('credit').first()
                user_credit = credit.get('credit', 0) if credit else 0  # Default to 0 if no record

                print(f"User Credit: {user_credit}, Required: {count}")

                if user_credit >= count:
                    response = DND_filter(file, output_format, request)
                    # Update user credit in database
                    new_credit=user_credit-count
                    DND_credit.objects.filter(user_name=request.user).update(credit=new_credit)
                    msg = "DND filter done successfully"
                else:
                    msg = "You don't have sufficient credit to filter the data"

            else:
                msg = "Invalid file format. Only .txt files are allowed."

        else:
            msg = "Invalid form submission."

    else:
        form = file_upload()
        msg = None  # No message on GET request

    user_files = DNDFile.objects.filter(user=request.user)  # Fetch only once
    return render(request, 'dnd.html', {'form': form, 'msg': msg, 'user_files': user_files})


#delete DND and NON dnd files 
def delete_dndfile(request, id):
    instance=DNDFile.objects.filter(user=request.user, id=id)
    instance.delete()
    return redirect('dnd_data_filter')