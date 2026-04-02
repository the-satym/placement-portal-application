from flask import Blueprint, render_template, request, session, flash, redirect, url_for
from sqlalchemy.testing.suite.test_reflection import users
from werkzeug.security import generate_password_hash
from models import Users, db,Organizations,Applications,Students,Recruitment,Resumes,Notifications,Blogs

admin_bp = Blueprint('admin', __name__, url_prefix='/super-admin')

def create_default_admin():
    admin=Users.query.filter_by(user_type="super-admin").first()

    if not admin:
        new_admin=Users(
            user_type = "super-admin",
            email="connect.satym@gmail.com",
            password_hash=generate_password_hash("admin-123"),
            phone=9569802669,
            is_active=True
        )
        db.session.add(new_admin)
        db.session.commit()
        print("admin created")


@admin_bp.route('/dashboard', methods=['GET'])
def admin_dashboard():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403


    total_drives = Recruitment.query.all()
    total_students = Students.query.all()
    total_organizations = Organizations.query.all()
    total_applications = Applications.query.all()

    blogs = Blogs.query.order_by(Blogs.created_at.desc()).limit(5).all()
    user = Users.query.get(session.get('user_id'))

    return render_template(
        'admin/admin-dashboard.html',
        total_students=total_students,
        total_organizations=total_organizations,
        total_drives=total_drives,
        total_applications=total_applications,
        blogs=blogs,
        user=user
    )
@admin_bp.route('/all-drives', methods=['GET'])
def all_drives():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    query = request.args.get('query', '').strip()

    if query:
        drives = [
            d for d in Recruitment.query.all()
            if query.lower() in (d.title or '').lower()
            or query.lower() in (d.drive_status or '').lower()
            or query.lower() in (d.organization.name or '').lower()
        ]
    else:
        drives = Recruitment.query.all()

    return render_template(
        'admin/all-drives.html',
        drives=drives,
        query=query,
        user=Users.query.get(session.get('user_id'))  # fixed nested session.get bug
    )

@admin_bp.route('/edit-drive/<int:drive_id>', methods=['GET', 'POST'])
def edit_drive(drive_id):
    if session.get('user_type') != 'super-admin':
        return "Unauthorized", 403

    drive = Recruitment.query.filter_by(drive_id=drive_id).first()
    if not drive:
        flash('Drive not found.', 'error')
        return redirect(url_for('admin.all_drives', user_id=session.get('user_id')))

    org = Organizations.query.get(drive.org_id)
    user = Users.query.get(session.get('user_id'))

    if request.method == 'POST':
        drive.drive_status = request.form.get('drive_status')

        db.session.commit()
        flash('Drive updated successfully.', 'success')
        return redirect(url_for('admin.all_drives', user_id=session.get('user_id')))

    return render_template(
        'organization/view-or-edit-drive.html',
        drive=drive,
        organization=org,
        user=user,
        can_edit=True
    )



@admin_bp.route('/all-organizations',methods=['GET','POST'])
def all_organizations():
    user_id = session.get('user_id')
    user_type = session.get('user_type')

    if user_type != 'super-admin':
        return "Unauthorized", 403

    if request.method == 'POST':
        org_id = request.form.get('org_id')
        new_status = request.form.get('status')

        if not org_id or not new_status:
            flash('Invalid request.', 'danger')
            return redirect(url_for('admin.all_organizations'))

        org = Organizations.query.get(int(org_id))

        if org:
            org.verification_status = new_status
            db.session.commit()
            flash(f'Organization successfully marked as {new_status}.', 'success')
        else:
            flash('Organization not found.', 'danger')

        return redirect(url_for('admin.manage_organizations'))

    # GET — load organizations
    query = request.args.get('query', '').strip()

    if query:
        org = [
            o for o in Organizations.query.all()
            if query.lower() in (o.name or '').lower()
               or query.lower() in (o.user.email or '').lower()
               or query.lower() in (o.user.phone or '').lower()
               or query.lower() in (o.verification_status or '').lower()
        ]
    else:
        org = Organizations.query.all()

    return render_template(
        'admin/all-organizations.html',
        org=org,
        query=query,
        user=Users.query.get(user_id)
    )
@admin_bp.route('/organization/<org_id>/profile', methods=['GET', 'POST'])
def edit_organization_profile(org_id):
    if session.get('user_type') != 'super-admin':
        return "Unauthorized", 403

    org = Organizations.query.filter_by(org_id=org_id).first()
    if not org:
        flash('Organization not found.', 'error')
        return redirect(url_for('admin.all_organizations', user_id=session.get('user_id')))

    profile_user = Users.query.get(org.user_id)  # org's user object
    user = Users.query.get(session.get('user_id'))  # logged in admin

    if request.method == 'POST':
        org.name = request.form.get('name')
        org.website = request.form.get('website')
        org.description = request.form.get('description')
        org.address = request.form.get('address')
        org.hiring_status = request.form.get('hiring_status')
        org.verification_status = request.form.get('verification_status')  # admin only

        link = request.form.get('profile_pic')
        profile = link.split("/d/")[1].split("/")[0] if link else None
        if profile:
            profile_user.profile_pic = profile

        db.session.commit()
        flash('Organization profile updated successfully.', 'success')
        return redirect(url_for('admin.all_organizations', user_id=session.get('user_id')))

    return render_template(
        'organization/organization-profile.html',
        org=org,
        user=user,
        profile_user=profile_user,
        can_edit=True
    )

@admin_bp.route('/all-students', methods=['GET'])
def all_students():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    query = request.args.get('query', '').strip()

    if query:
        std = [
            s for s in Students.query.all()
            if query.lower() in (s.first_name or '').lower()
            or query.lower() in (s.last_name or '').lower()
            or query.lower() in (s.user.email or '').lower()
            or query.lower() in (s.user.phone or '').lower()
            or query.lower() in (s.student_status or '').lower()
        ]
    else:
        std = Students.query.all()

    return render_template(
        'admin/all-students.html',
        std=std,
        query=query,
        user=Users.query.get(session.get('user_id'))
    )

@admin_bp.route('/student-profile/edit/<int:std_id>', methods=['GET', 'POST'])
def edit_student_profile(std_id):
    if session.get('user_type') != 'super-admin':
        return "Unauthorized", 403

    student = Students.query.filter_by(std_id=std_id).first()
    if not student:
        flash('Student not found.', 'error')
        return redirect(url_for('admin.all_students', user_id=session.get('user_id')))

    user = Users.query.get(student.user_id)

    if request.method == 'POST':
        student.first_name = request.form.get('first_name')
        student.last_name = request.form.get('last_name')
        student.gender = request.form.get('gender')
        student.enrolled_course = request.form.get('course')
        student.qualifying_year = request.form.get('qualify_year')
        student.cgpa = float(request.form.get('cgpa')) if request.form.get('cgpa') else None
        student.skills = request.form.get('skills')
        student.about_me = request.form.get('about_me')
        student.student_status = request.form.get('status')

        link = request.form.get('profile_pic')
        profile = link.split("/d/")[1].split("/")[0] if link else None
        if profile:
            user.profile_pic = profile

        db.session.commit()
        flash('Student profile updated successfully.', 'success')
        return redirect(url_for('admin.all_students', user_id=session.get('user_id')))

    return render_template(
        'students/student-profile.html',
        student=student,
        user=Users.query.get(session.get('user_id')),
        profile_user=user,
        can_edit=True
    )

@admin_bp.route('/all-applications', methods=['GET'])
def all_applications():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    query = request.args.get('query', '').strip()

    if query:
        applications = [
            a for a in Applications.query.all()
            if query.lower() in (a.student.first_name or '').lower()
            or query.lower() in (a.student.last_name or '').lower()
            or query.lower() in (a.student.user.email or '').lower()
            or query.lower() in (a.drive.title or '').lower()
            or query.lower() in (a.status or '').lower()
        ]
    else:
        applications = Applications.query.all()

    return render_template(
        'admin/all-applications.html',
        applications=applications,
        query=query,
        user=Users.query.get(session.get('user_id'))
    )
@admin_bp.route('/all-blogs', methods=['GET'])
def all_blogs():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    query = request.args.get('query', '').strip()

    if query:
        blogs = [
            b for b in Blogs.query.all()
            if query.lower() in (b.title or '').lower()
        ]
    else:
        blogs = Blogs.query.all()

    return render_template(
        'admin/all-blogs.html',
        blogs=blogs,
        query=query,
        user=Users.query.get(session.get('user_id'))
    )

@admin_bp.route('/add-blog', methods=['GET','POST'])
def add_blog():
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        user_id = session.get('user_id')
        author = 'Satyam (Web Admin - HireSphere)'

        new_blog = Blogs(
            user_id=user_id,
            title=title,
            content=content,
            author = author

        )
        db.session.add(new_blog)
        db.session.commit()
        flash('Blog post added successfully!', 'success')
        return redirect(url_for('admin.admin_dashboard', user_id=user_id))
    return render_template('admin/add-blog.html',user=Users.query.get(session.get('user_id')))

@admin_bp.route('/edit-blog/<int:blog_id>', methods=['GET', 'POST'])
def edit_blog(blog_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    blog = Blogs.query.get(blog_id)
    if not blog:
        flash('Blog not found.', 'error')
        return redirect(url_for('admin.all_blogs', user_id=session.get('user_id')))

    if request.method == 'POST':
        blog.title = request.form.get('title')
        blog.content = request.form.get('content')

        db.session.commit()
        flash('Blog updated successfully.', 'success')
        return redirect(url_for('admin.all_blogs', user_id=session.get('user_id')))

    return render_template(
        'admin/edit-blog.html',
        blog=blog,
        user=Users.query.get(session.get('user_id'))
    )

@admin_bp.route('/delete-blog/<int:blog_id>', methods=['POST'])
def delete_blog(blog_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403
    blog = Blogs.query.get(blog_id)
    if blog:
        db.session.delete(blog)
        db.session.commit()
        flash('Blog post deleted successfully!', 'success')
    else:
        flash('Blog post not found.', 'danger')
    return redirect(url_for('admin.all_blogs'))

@admin_bp.route('/delete-drive/<int:drive_id>', methods=['POST'])
def delete_drive(drive_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403
    drive = Recruitment.query.get(drive_id)
    if drive:
        db.session.delete(drive)
        db.session.commit()
        flash('Drive deleted successfully!', 'success')
    else:
        flash('Drive not found.', 'danger')
    return redirect(url_for('admin.all_drives'))

@admin_bp.route('/delete-organization/<int:org_id>', methods=['POST'])
def delete_organization(org_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    org = Organizations.query.get(org_id)
    if not org:
        flash('Organization not found.', 'danger')
        return redirect(url_for('admin.all_organizations'))

    # 1. Delete all applications linked to each drive of this org
    all_drives = Recruitment.query.filter_by(org_id=org_id).all()
    for drive in all_drives:
        Applications.query.filter_by(drive_id=drive.drive_id).delete()

    # 2. Delete all drives of this org
    Recruitment.query.filter_by(org_id=org_id).delete()

    # 3. Delete the org's user account
    Users.query.filter_by(user_id=org.user_id).delete()

    # 4. Delete the org itself
    db.session.delete(org)

    db.session.commit()
    flash('Organization deleted successfully!', 'success')
    return redirect(url_for('admin.all_organizations'))

@admin_bp.route('/delete-student/<int:std_id>', methods=['POST'])
def delete_student(std_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    student = Students.query.get(std_id)
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.all_students'))

    # 1. Delete all applications submitted by this student
    Applications.query.filter_by(std_id=std_id).delete()

    # 2. Delete the student's user account
    Users.query.filter_by(user_id=student.user_id).delete()

    Resumes.query.filter_by(std_id=std_id).delete()

    # 3. Delete the student itself
    db.session.delete(student)

    db.session.commit()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('admin.all_students'))

@admin_bp.route('/delete-application/<int:app_id>', methods=['POST'])
def delete_application(app_id):
    if session.get('user_type') != "super-admin":
        return "Unauthorized", 403

    application = Applications.query.get(app_id)
    if not application:
        flash('Application not found.', 'danger')
        return redirect(url_for('admin.all_applications'))

    db.session.delete(application)
    db.session.commit()
    flash('Application deleted successfully!', 'success')
    return redirect(url_for('admin.all_applications'))

