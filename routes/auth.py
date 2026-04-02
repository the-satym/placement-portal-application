from flask import Blueprint, render_template, request, session, redirect,url_for, flash
from sqlalchemy import or_
from werkzeug.security import check_password_hash, generate_password_hash
from models import Users,Students,Organizations,db,Recruitment,Blogs
from datetime import datetime
from models import Organizations,Students
auth_bp = Blueprint('auth', __name__)

#----------------------------------------------------------------------------------------------------------------------------
#signup routes logic
#----------------------------------------------------------------------------------------------------------------------------


@auth_bp.route('/student-signup', methods=['GET', 'POST'])
def student_signup():
    if request.method == "POST":
        firstname=request.form.get('firstname')
        lastname=request.form.get('lastname')
        email=request.form.get('email')
        phone=request.form.get('phone')
        gender=request.form.get('gender')
        #dob is in string format
        dob_str=request.form.get('dob')
        #dob is now converted into date format using datetime.strptime
        dob=datetime.strptime(dob_str, "%Y-%m-%d").date() if dob_str else None
        password=request.form.get('password')
        confirm=request.form.get('confirm_password')
        if password == confirm:
            new_user=Users(
                user_type='student',
                email=email,
                password_hash=generate_password_hash(password),
                phone=phone,
                is_active=True,
            )
            db.session.add(new_user)
            db.session.flush()

            new_std=Students(
                user_id=new_user.user_id,
                first_name=firstname,
                last_name=lastname,
                dob=dob,
                gender=gender,
            )
            db.session.add(new_std)
            db.session.commit()
            return redirect(url_for('auth.student_login'))
        else:
            return "password and confirm password does not match"
    return render_template('auth/student-signup.html')


@auth_bp.route('/organization-signup', methods=['GET', 'POST'])
def organization_signup():
    if request.method == 'POST':
        name=request.form.get('name')
        email=request.form.get('email')
        phone=request.form.get('phone')
        website=request.form.get('website')
        address=request.form.get('address')
        description=request.form.get('description')
        hiring_status=request.form.get('hiring_status')
        password=request.form.get('password')
        confirm=request.form.get('confirm_password')
        if password == confirm:
            new_user = Users(
                user_type='organization',
                email=email,
                password_hash=generate_password_hash(password),
                phone=phone,
                is_active=True,
            )
            db.session.add(new_user)
            db.session.flush()
            new_org = Organizations(
                user_id=new_user.user_id,
                name=name,
                website=website,
                address=address,
                description=description,
                hiring_status=hiring_status,
            )
            db.session.add(new_org)
            db.session.commit()
            return redirect(url_for('auth.organization_login'))
        else:
            return "password and confirm password does not match"
    return render_template('auth/organization-signup.html')

#----------------------------------------------------------------------------------------------------------------------------
#login routes logic
#----------------------------------------------------------------------------------------------------------------------------

@auth_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    return handle_login('super-admin','auth/admin-login.html')


@auth_bp.route('/student/login', methods=['GET', 'POST'])
def student_login():
    return handle_login('student','auth/student-login.html')


@auth_bp.route('/organization/login', methods=['GET', 'POST'])
def organization_login():
    return handle_login('organization','auth/organization-login.html')


def handle_login(expected_role,template):
    if request.method == "POST":

        login_id=request.form.get("phone")
        password=request.form.get("password")

        user = Users.query.filter(or_(Users.phone==login_id,Users.email==login_id)).first()

        if user and check_password_hash(user.password_hash,password):
            if user.user_type == expected_role:
                session["user_id"]=user.user_id
                session["user_type"]=user.user_type
                org_id= Organizations.query.filter_by(user_id=user.user_id).first()
                std_id= Students.query.filter_by(user_id=user.user_id).first()
                userinfo=Users.query.filter_by(user_id=user.user_id).first()
                blog = Blogs.query.all()
                if user.user_type == "super-admin":
                    return redirect(url_for("admin.admin_dashboard",user_type=user.user_type,user_id=user.user_id,userinfo=userinfo, blog=blog))
                elif user.user_type == "student":
                    return redirect(url_for("students.student_dashboard",user_type=user.user_type,std_id=std_id,user_id=user.user_id))
                elif user.user_type == "organization":
                    return redirect(url_for("organizations.organization_dashboard",user_type=user.user_type, org_id=org_id,user_id=user.user_id))
        else:
            flash("Invalid phone/email or password or user type", "danger")
            login_routes = {
                'student': 'auth.student_login',
                'organization': 'auth.organization_login',
                'super-admin': 'auth.admin_login'
            }
            return redirect(url_for(login_routes.get(expected_role)))

    return render_template(template)

#----------------------------------------------------------------------------------------------------------------------------
#logout route logic
#----------------------------------------------------------------------------------------------------------------------------

@auth_bp.route('/logout')
def logout():
    usertype=session.get('user_type')
    if usertype=='super-admin':
        return handle_logout('auth.admin_login')
    elif usertype=='student':
        return handle_logout('auth.student_login')
    elif usertype=='organization':
        return handle_logout('auth.organization_login')

def handle_logout(template):
    session.clear()
    return redirect(url_for(template))

