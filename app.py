from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
import mysql.connector
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import serial
import time
import threading

app = Flask(__name__)
app.secret_key = 'your_super_secret_key'  # Required for session
# ---------------- Arduino Setup ----------------
arduino = None
arduino_lock = threading.Lock()

def init_arduino():
    global arduino
    try:
        arduino_port = "COM3"
        baud_rate = 9600
        arduino = serial.Serial(arduino_port, baud_rate, timeout=1)
        print("✅ Connected to", arduino.port)
        time.sleep(2)  # wait for Arduino reset
    except Exception as e:
        print("⚠️ Arduino not connected:", e)
        arduino = None

def send_to_arduino(cmd: str):
    global arduino
    if not arduino:
        print("⚠️ Arduino not available.")
        return
    try:
        if isinstance(cmd, str):
            cmd = cmd.encode()
        with arduino_lock:
            arduino.write(cmd)
        print(f"📤 Sent to Arduino: {cmd}")
    except Exception as e:
        print("Arduino write error:", e)


# Call initialization once at startup
init_arduino()

# Connect to DB
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # Replace with your MySQL password
        database='flask_db'
    )
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
@app.route('/')
def accueil():
    return render_template('accueil.html')

@app.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND role=%s",
                       (username, role))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password) :
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            flash('Login successful!', 'success')
            return redirect(url_for(f'{role}_dashboard'))
        else:
            flash('Invalid credentials or role mismatch.', 'danger')

    return render_template('login.html', role=role)


@app.route('/dashboard/reception', methods=['GET'])
def reception_dashboard():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM patient_info ORDER BY registration_time DESC")
    patients = cursor.fetchall()
    connection.close()
    return render_template('dashboards/reception.html', patients=patients)


@app.route('/register_patient_info', methods=['POST'])
def register_patient_info():
    full_name = request.form['full_name']
    age = request.form['age']
    gender = request.form['gender']
    national_id = request.form['national_id']

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO patient_info (full_name, age, gender, national_id, sent_to)
        VALUES (%s, %s, %s, %s,%s)
    """, (full_name, age, gender, national_id,'erdoctor'))
    connection.commit()
    connection.close()

    flash('Patient registered successfully!', 'success')
    return redirect(url_for('reception_dashboard'))
@app.route('/reception/profile')
def reception_profile():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (session['username'],))
    reception = cursor.fetchone()
    conn.close()

    return render_template('dashboards/reception_profile.html', reception=reception)


@app.route('/register_patient', methods=['POST'])
def register_patient():
    full_name = request.form.get('full_name')
    age = request.form.get('age')
    gender = request.form.get('gender')
    national_id = request.form.get('national_id')
    notes = request.form.get('notes')
    pain_start_date = request.form.get('pain_start_date')
    stroke_suspected = 'stroke_suspected' in request.form
    
    conn = get_db_connection()
    cursor = conn.cursor()

     # 🔍 Check if national_id already exists
    #cursor.execute("SELECT id FROM patients WHERE national_id = %s", (national_id,))
    #existing = cursor.fetchone()

    #if existing:
        #flash(f"❌ Patient with ID {national_id} already exists!", "danger")
        #conn.close()
        #return redirect(url_for("nurse_dashboard"))
    cursor.execute("""
        INSERT INTO patients (full_name, age, gender, national_id, symptoms, stroke_suspected,pain_start_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (full_name, age, gender, national_id, notes, stroke_suspected,pain_start_date))
    patient_id = cursor.lastrowid   # ✅ capture the new patient's ID

    # Emergency Notification Logic (LED later)
    if 'stroke_suspected' in request.form:
        cursor.execute("""
            INSERT INTO notifications (patient_id, triggered_by, sent_to)
            VALUES (%s,%s,'radiology,lab,neurologist')
        """, (patient_id, session.get('username')))

        
        # NEW: create emergency record (status RAISED)
        cursor.execute("""
            INSERT INTO emergencies (patient_id, status, raised_by)
            VALUES (%s, 'RAISED', %s)
        """, (patient_id, session.get('username')))

        
        flash('🚨 Emergency notification sent!', 'danger')
            # 🔴 Trigger Arduino LED ON
        if arduino:
            try:
                send_to_arduino('1')   # 🔴 turn LED ON
            except Exception as e:
                print("Arduino write error:", e)
    else:
        cursor.execute("""
            INSERT INTO notifications (patient_id, triggered_by, sent_to)
            VALUES (%s,%s,'radiology,lab,neurologist')
        """, (patient_id, session.get('username')))

    flash('Patient registered successfully.', 'success')
    # 2️⃣ Delete the same patient from patient_info
    cursor.execute("DELETE FROM patient_info WHERE national_id = %s AND sent_to = 'erdoctor'", (national_id,))
   

    conn.commit()
    conn.close()
    flash('Patient registered successfully!', 'success')
    return redirect(url_for('ERdoctor_dashboard'))

# Any department can start treatment (LED OFF)
@app.route('/begin_treatment/<int:patient_id>', methods=['POST'])
def begin_treatment(patient_id):
    if 'role' not in session or session['role'] not in ('lab','radiology','neurologist'):
        flash('Unauthorized', 'danger')
        return redirect(url_for('login', role='lab'))

    conn = get_db_connection()
    cursor = conn.cursor()

    # Only flip from RAISED -> IN_PROGRESS once (first click wins)
    cursor.execute("""
        UPDATE emergencies
        SET status='IN_PROGRESS',
            in_progress_by=%s,
            in_progress_at=NOW()
        WHERE patient_id=%s AND status='RAISED'
        """, (session.get('username'), patient_id))
    changed = cursor.rowcount
    conn.commit()
    cursor.close()
    conn.close()

    if changed:
        # First department to start → LED OFF
        send_to_arduino('0')
        flash('Emergency acknowledged. Treatment started. Alarm silenced.', 'success')
    else:
        flash('Emergency already acknowledged or no active emergency found.', 'info')

    # Send them back to their dashboard
    return redirect(url_for(f"{session['role']}_dashboard"))




# Dashboard routes for each department
@app.route('/dashboard/ERdoctor')
def ERdoctor_dashboard():
    if 'role' in session and session['role'] == 'ERdoctor':
        query = request.args.get('query')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Get notified patients
        cursor.execute("""
            SELECT pi.id, pi.full_name, pi.national_id, pi.age, pi.gender
            FROM patient_info pi
            
        """)
        patient_info = cursor.fetchall()
        

        if query:
            cursor.execute("""
                SELECT * FROM patients 
                WHERE full_name LIKE %s OR national_id LIKE %s 
                ORDER BY registration_time DESC
            """, (f"%{query}%", f"%{query}%"))
        else:
            cursor.execute("SELECT * FROM patients ORDER BY registration_time DESC")

        patients = cursor.fetchall()
        #Fetch all reports
        # 2. Lab Results
        cursor.execute("""
            SELECT * FROM lab_results
            ORDER BY result_time DESC
        """)
        lab_results = cursor.fetchall()

        # 3. Radiology Reports
        cursor.execute("""
            SELECT * FROM radiology_reports
            ORDER BY report_time DESC
        """)
        radiology_reports = cursor.fetchall()
         # 4. neurologist Reports
        cursor.execute("""
            SELECT * FROM neuro_diagnosis
            ORDER BY diagnosis_time DESC
        """)
        neuro_diagnosis = cursor.fetchall()
        # Determine which patients are ready for final review (appear in all 3 departments)
        cursor.execute("""
            SELECT DISTINCT p.*
            FROM patients p
            WHERE p.id IN (SELECT patient_id FROM lab_results)
              AND p.id IN (SELECT patient_id FROM radiology_reports)
              AND p.id IN (SELECT patient_id FROM neuro_diagnosis)
              AND (p.status IS NULL OR p.status != 'CLOSED')
            ORDER BY p.registration_time DESC
        """)
        ready_patients = cursor.fetchall()
        
        conn.close()
        return render_template(
            'dashboards/ERdoctor.html',
            patient_info=patient_info,
            patients=patients,
            ready_patients=ready_patients,
            lab_results=lab_results,
            radiology_reports=radiology_reports,
            neuro_diagnosis=neuro_diagnosis
        )
    return redirect(url_for('login', role='ERdoctor'))

@app.route('/patient/<string:national_id>', methods=['GET', 'POST'])
def patient_profile(national_id):
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if start_date and end_date:
        cursor.execute("""
            SELECT * FROM patients 
            WHERE national_id = %s 
              AND registration_time BETWEEN %s AND %s
            ORDER BY registration_time DESC
        """, (national_id, start_date + " 00:00:00", 
        end_date + " 23:59:59"))
    else:
        cursor.execute("""
            SELECT * FROM patients 
            WHERE national_id = %s 
            ORDER BY registration_time DESC
        """, (national_id,))

    records = cursor.fetchall()
    
     #  Handle no records
    if not records:
        conn.close()
        return render_template(
            'dashboards/patient_profile.html',
            records=[],
            lab_reports=[],
            neuro_reports=[],
            radiology_reports=[],
            erdoctor_treatments = [],
            national_id=national_id,
            no_records=True,
            back_link=url_for(f"{session['role']}_dashboard")
        )
     # Collect patient IDs from records (in case the same patient has multiple hospitalizations)
    patient_ids = [r["id"] for r in records]

    # Lab history
    cursor.execute("""
        SELECT * FROM lab_results
        WHERE patient_id IN (%s)
        ORDER BY result_time DESC
    """ % (",".join(["%s"] * len(patient_ids))), tuple(patient_ids))
    lab_reports = cursor.fetchall()
    # Radiology history
    cursor.execute("""
        SELECT * FROM radiology_reports
        WHERE patient_id IN (%s)
        ORDER BY report_time DESC
    """ % (",".join(["%s"] * len(patient_ids))), tuple(patient_ids))
    radiology_reports = cursor.fetchall()

    # Neuro history (treatment included here)
    cursor.execute("""
        SELECT * FROM neuro_diagnosis
        WHERE patient_id IN (%s)
        ORDER BY diagnosis_time DESC
    """ % (",".join(["%s"] * len(patient_ids))), tuple(patient_ids))
    neuro_reports = cursor.fetchall()

    # ERdoctor history (treatment included here)
    cursor.execute("""
        SELECT * FROM erdoctor_treatments
        WHERE patient_id IN (%s)
        ORDER BY date_submitted DESC
    """ % (",".join(["%s"] * len(patient_ids))), tuple(patient_ids))
    erdoctor_treatments = cursor.fetchall()

    back_link = url_for(f"{session['role']}_dashboard")


    conn.close()

    # Pass everything to template
    return render_template(
        'dashboards/patient_profile.html',
        records=records,
        lab_reports=lab_reports,
        neuro_reports=neuro_reports,
        radiology_reports=radiology_reports,
        erdoctor_treatments = erdoctor_treatments,
        national_id=national_id,
        back_link = back_link  #  pass it to template
    )

@app.route('/ERdoctor/profile')
def ERdoctor_profile():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (session['username'],))
    ERdoctor = cursor.fetchone()
    conn.close()

    return render_template('dashboards/ERdoctor_profile.html', ERdoctor=ERdoctor)


@app.route('/dashboard/lab', methods=['GET', 'POST'])
def lab_dashboard():
    if 'role' in session and session['role'] == 'lab':
        query = request.args.get('query')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Get notified patients
        cursor.execute("""
            SELECT p.id, p.full_name, p.national_id, p.age, p.gender, p.stroke_suspected, p.symptoms,
                   e.status AS emergency_status
            FROM patients p
            JOIN notifications n ON p.id = n.patient_id
            LEFT JOIN emergencies e ON p.id = e.patient_id
            WHERE FIND_IN_SET('lab', n.sent_to)
            ORDER BY n.alert_time DESC
        """)
        patients = cursor.fetchall()

        # Lab results, with search if query exists
        
        if query:
            cursor.execute("""
                SELECT r.*, p.national_id, p.symptoms AS symptom
                FROM lab_results r
                JOIN patients p ON r.patient_id = p.id
                WHERE p.full_name LIKE %s OR p.national_id LIKE %s
                ORDER BY r.result_time DESC
            """, (f"%{query}%", f"%{query}%"))
        else:
            cursor.execute("""
                SELECT r.*, p.national_id, p.symptoms AS symptom
                FROM lab_results r
                JOIN patients p ON r.patient_id = p.id
                ORDER BY r.result_time DESC
            """)
        results = cursor.fetchall()
        conn.close()
        if query and not results:
            flash('❗ No patient exists with that name or ID.', 'warning')

        return render_template('dashboards/lab.html', patients=patients, results=results)
    
    return redirect(url_for('login', role='lab'))

@app.route('/submit_lab_result', methods=['POST'])
def submit_lab_result():
    if 'role' in session and session['role'] == 'lab':
        name = request.form['name']
        patient_id = request.form['patient_id']
        test_name = request.form.getlist('test_name[]')
        result = request.form.getlist('result[]')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        symptom = request.form.get('symptom', '')

        for i in range(len(test_name)):
            cursor.execute("""
                INSERT INTO lab_results (name,patient_id, symptom, test_name, result)
                VALUES (%s,%s, %s, %s, %s)
            """, (
                name,
                patient_id,
                symptom,
                test_name[i],
                result[i]
            ))
        # Remove 'lab' from the sent_to field or delete notification if only lab is left
        cursor.execute("SELECT sent_to FROM notifications WHERE patient_id = %s", (patient_id,))
        notification = cursor.fetchone()

        if notification:
            departments = notification['sent_to'].split(',')
            if 'lab' in departments:
                departments.remove('lab')
                if departments:
                    new_sent_to = ','.join(departments)
                    cursor.execute("UPDATE notifications SET sent_to = %s WHERE patient_id = %s", (new_sent_to, patient_id))
                else:
                    cursor.execute("DELETE FROM notifications WHERE patient_id = %s", (patient_id,))


        conn.commit()

        conn.close()

        flash('All Test results submitted successfully!', 'success')
        return redirect(url_for('lab_dashboard'))

    
    flash('Laboratory results submitted successfully!', 'success')
    return redirect(url_for('login', role='lab'))
@app.route('/lab/profile')
def lab_profile():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (session['username'],))
    lab = cursor.fetchone()
    conn.close()

    return render_template('dashboards/laboratory_profile.html', lab=lab)

@app.route('/dashboard/radiology')
def radiology_dashboard():
    if 'role' in session and session['role'] == 'radiology':
        query = request.args.get('query')
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Patients that need radiology
        cursor.execute("""
            SELECT p.id, p.full_name, p.national_id,p.age, p.gender, p.stroke_suspected, p.symptoms,
                   e.status AS emergency_status
            FROM patients p
            JOIN notifications n ON p.id = n.patient_id
            LEFT JOIN emergencies e ON p.id = e.patient_id
            WHERE FIND_IN_SET('radiology', n.sent_to)
            ORDER BY n.alert_time DESC
        """)
        patients = cursor.fetchall()

        # ✅ Fetch reports, optionally filtered by search query
        if query:
            cursor.execute("""
                SELECT r.*, p.national_id, p.symptoms AS symptom
                FROM radiology_reports r
                JOIN patients p ON r.patient_id = p.id
                WHERE p.full_name LIKE %s OR p.national_id LIKE %s
                ORDER BY r.report_time DESC
            """, (f"%{query}%", f"%{query}%"))
        else:
            cursor.execute("""
                SELECT r.*, p.national_id, p.symptoms AS symptom
                FROM radiology_reports r
                JOIN patients p ON r.patient_id = p.id
                ORDER BY r.report_time DESC
            """)
        reports = cursor.fetchall()

        if query and not reports:
            flash('❗ No patient exists with that name or ID.', 'warning')

        conn.close()
        return render_template('dashboards/radiology.html', patients=patients, reports=reports)


    return redirect(url_for('login', role='radiology'))

@app.route('/submit_radiology_report', methods=['POST'])
def submit_radiology_report():
    name = request.form['name']
    patient_id = request.form['patient_id']
    entry_count = int(request.form['entry_count'])

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    symptom = request.form.get('symptom', '')

    for i in range(entry_count):
        images = request.files.getlist(f'images_{i}[]')
        findings = request.form.get(f'findings_{i}')

        for image in images:
            if image:
                filename = secure_filename(image.filename)
                image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

                # INSERT into your radiology_reports table
                cursor.execute("""
                    INSERT INTO radiology_reports (name,patient_id,symptom, image_url, findings, report_time)
                    VALUES (%s,%s,%s, %s, %s, %s)
                """, (name,patient_id,symptom, filename, findings, datetime.now()))
        # Remove 'lab' from the sent_to field or delete notification if only lab is left
        cursor.execute("SELECT sent_to FROM notifications WHERE patient_id = %s", (patient_id,))
        notification = cursor.fetchone()

        if notification:
            departments = notification['sent_to'].split(',')
            if 'radiology' in departments:
                departments.remove('radiology')
                if departments:
                    new_sent_to = ','.join(departments)
                    cursor.execute("UPDATE notifications SET sent_to = %s WHERE patient_id = %s", (new_sent_to, patient_id))
                else:
                    cursor.execute("DELETE FROM notifications WHERE patient_id = %s", (patient_id,))


    conn.commit()
    cursor.close()
    conn.close()

    flash("Radiology report(s) submitted.", "success")
    return redirect(url_for('radiology_dashboard'))

@app.route('/radiology/profile')
def radiology_profile():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (session['username'],))
    radiology = cursor.fetchone()
    conn.close()

    return render_template('dashboards/radiology_profile.html', radiology=radiology)

@app.route('/dashboard/neurologist')
def neurologist_dashboard():
    if 'role' in session and session['role'] == 'neurologist':
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = request.args.get('query')

        # 1. Patients needing neurologist attention
        cursor.execute("""
            SELECT p.id, p.full_name, p.age, p.gender, p.national_id, p.symptoms,
                   e.status AS emergency_status
            FROM patients p
            JOIN notifications n ON p.id = n.patient_id
            LEFT JOIN emergencies e ON p.id = e.patient_id
            WHERE FIND_IN_SET('neurologist', n.sent_to)
            ORDER BY n.alert_time DESC
        """)
        patients = cursor.fetchall()

        # 2. Lab Results
        cursor.execute("""
            SELECT * FROM lab_results
            ORDER BY result_time DESC
        """)
        lab_results = cursor.fetchall()

        # 3. Radiology Reports
        cursor.execute("""
            SELECT * FROM radiology_reports
            ORDER BY report_time DESC
        """)
        radiology_reports = cursor.fetchall()
        if query:
            cursor.execute("""
                SELECT d.*, p.full_name, p.national_id
                FROM neuro_diagnosis d
                JOIN patients p ON d.patient_id = p.id
                WHERE p.full_name LIKE %s OR p.national_id LIKE %s
                ORDER BY d.diagnosis_time DESC
                """, (f"%{query}%", f"%{query}%"))
            neuro_diagnoses = cursor.fetchall()
            #if not neuro_diagnoses:
             #   flash("❗ No diagnoses found for that name or ID.", "warning")
        else:
            cursor.execute("""
                SELECT d.*, p.full_name, p.national_id
                FROM neuro_diagnosis d
                JOIN patients p ON d.patient_id = p.id
                ORDER BY d.diagnosis_time DESC
                """)
            neuro_diagnoses = cursor.fetchall()
        conn.close()
        return render_template(
            'dashboards/neurologist.html',
            patients=patients,
            lab_results=lab_results,
            radiology_reports=radiology_reports,
            neuro_diagnoses=neuro_diagnoses,
            query=query 
        )

    return redirect(url_for('login', role='neurologist'))
@app.route('/submit_neuro_diagnosis', methods=['POST'])
def submit_neuro_diagnosis():
    if 'role' in session and session['role'] == 'neurologist':
        name = request.form['name']
        patient_id = request.form['patient_id']
        diagnosis = request.form['diagnosis']
        treatment = request.form['treatment']

        conn = get_db_connection() 
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO neuro_diagnosis (name,patient_id, diagnosis, treatment, diagnosis_time)
            VALUES (%s,%s, %s, %s, NOW())
        """, (name,patient_id, diagnosis, treatment))

        # Remove 'neurologist' from notification
        cursor.execute("SELECT sent_to FROM notifications WHERE patient_id = %s", (patient_id,))
        row = cursor.fetchone()
        if row:
            sent_to = row[0].split(',')
            if 'neurologist' in sent_to:
                sent_to.remove('neurologist')
                if sent_to:
                    cursor.execute("UPDATE notifications SET sent_to = %s WHERE patient_id = %s", (','.join(sent_to), patient_id))
                else:
                    cursor.execute("DELETE FROM notifications WHERE patient_id = %s", (patient_id,))

        conn.commit()
        cursor.close()
        conn.close()

        flash("Diagnosis submitted.", "success")
        return redirect(url_for('neurologist_dashboard'))

    return redirect(url_for('login', role='neurologist'))

@app.route('/neurologist/profile')
def neurologist_profile():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (session['username'],))
    neurologist = cursor.fetchone()
    conn.close()

    return render_template('dashboards/neurologist_profile.html', neurologist=neurologist)

@app.route('/submit_final_treatment', methods=['POST'])
def submit_final_treatment():
    if 'role' not in session or session['role'] != 'ERdoctor':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('login', role='ERdoctor'))

    patient_id = request.form.get('patient_id')
    final_treatment = request.form.get('final_treatment')

    conn = get_db_connection()
    cursor = conn.cursor()

    # ✅ Insert or update final treatment table
    cursor.execute("""
        INSERT INTO ERdoctor_treatments (patient_id, final_treatment, doctor_name, date_submitted)
        VALUES (%s, %s, %s, NOW())
    """, (patient_id, final_treatment, session.get('full_name')))

    # ✅ Mark patient as "done"
    cursor.execute("""
        UPDATE patients
        SET status = 'CLOSED'
        WHERE id = %s
    """, (patient_id,))

    conn.commit()
    conn.close()

    flash('✅ Final treatment submitted successfully. Case closed.', 'success')
    return redirect(url_for('ERdoctor_dashboard'))


@app.route('/logout')
def logout():
    session.pop('user', None)
    #flash('You have been logged out.', 'info')
    return redirect(url_for('accueil'))

if __name__ == '__main__':
    #app.run(debug=True)
    app.run(debug=False, use_reloader=False)