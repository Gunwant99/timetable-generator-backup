from flask import Flask, request, jsonify, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import uuid
import random
import math
import csv
from io import StringIO

app = Flask(__name__)
CORS(app)

# --- POSTGRESQL CONNECTION ---
# IMPORTANT: Change YOUR_PASSWORD_HERE to your actual Postgres password!
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:gunwant@localhost:5432/timetable_backup_db'  
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- DATABASE MODELS ---
class Faculty(db.Model):
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    short_code = db.Column(db.String(10), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    max_hours_per_day = db.Column(db.Integer, nullable=False)
    availability = db.Column(db.JSON, nullable=False) 

class Room(db.Model):
    id = db.Column(db.String, primary_key=True)
    room_number = db.Column(db.String(20), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(50), nullable=False)
    building = db.Column(db.String(50), nullable=False)

class Subject(db.Model):
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    department = db.Column(db.String(50), nullable=False)
    faculty_id = db.Column(db.String, nullable=True)
    color = db.Column(db.String(20), nullable=True)

class ClassSection(db.Model):
    id = db.Column(db.String, primary_key=True)
    section_name = db.Column(db.String(20), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    department = db.Column(db.String(50), nullable=False)
    student_strength = db.Column(db.Integer, nullable=False)

class TimetableEntry(db.Model):
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    day = db.Column(db.String(20), nullable=False)
    slot_index = db.Column(db.Integer, nullable=False)
    subject_id = db.Column(db.String, nullable=False)
    faculty_id = db.Column(db.String, nullable=False)
    room_id = db.Column(db.String, nullable=False)
    class_id = db.Column(db.String, nullable=False)
    is_lab = db.Column(db.Boolean, default=False)
    is_locked = db.Column(db.Boolean, default=False) 

with app.app_context():
    db.create_all()

# --- EXPORT ROUTES ---
@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['Day', 'Slot', 'Subject', 'Faculty', 'Room', 'Section'])
    
    entries = TimetableEntry.query.all()
    subjects = {s.id: s for s in Subject.query.all()}
    faculties = {f.id: f for f in Faculty.query.all()}
    rooms = {r.id: r for r in Room.query.all()}
    classes = {c.id: c for c in ClassSection.query.all()}

    for e in entries:
        cw.writerow([
            e.day, e.slot_index, 
            subjects.get(e.subject_id).name if e.subject_id in subjects else "Unknown",
            faculties.get(e.faculty_id).short_code if e.faculty_id in faculties else "??",
            rooms.get(e.room_id).room_number if e.room_id in rooms else "??",
            classes.get(e.class_id).section_name if e.class_id in classes else "??"
        ])
    
    response = make_response(si.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=college_timetable.csv"
    response.headers["Content-type"] = "text/csv"
    return response

# --- CORE API ROUTES ---
@app.route('/api/faculty', methods=['GET', 'POST'])
def manage_faculty():
    if request.method == 'GET':
        return jsonify([{'id': f.id, 'name': f.name, 'shortCode': f.short_code, 'department': f.department, 'availability': f.availability, 'maxHoursPerDay': f.max_hours_per_day} for f in Faculty.query.all()])
    data = request.json
    db.session.add(Faculty(id=data['id'], name=data['name'], short_code=data['shortCode'], department=data['department'], max_hours_per_day=data['maxHoursPerDay'], availability=data['availability']))
    db.session.commit()
    return jsonify({"m": "ok"}), 201

@app.route('/api/subjects', methods=['GET', 'POST'])
def manage_subjects():
    if request.method == 'GET':
        return jsonify([{'id': s.id, 'name': s.name, 'code': s.code, 'credits': s.credits, 'type': s.type, 'semester': s.semester, 'department': s.department, 'facultyId': s.faculty_id, 'color': s.color} for s in Subject.query.all()])
    data = request.json
    db.session.add(Subject(id=data['id'], name=data['name'], code=data['code'], credits=data['credits'], type=data['type'], semester=data['semester'], department=data['department'], faculty_id=data.get('facultyId'), color=data.get('color')))
    db.session.commit()
    return jsonify({"m": "ok"}), 201

@app.route('/api/classes', methods=['GET', 'POST'])
def manage_classes():
    if request.method == 'GET':
        return jsonify([{'id': c.id, 'sectionName': c.section_name, 'semester': c.semester, 'department': c.department, 'studentStrength': c.student_strength} for c in ClassSection.query.all()])
    data = request.json
    db.session.add(ClassSection(id=data['id'], section_name=data['sectionName'], semester=data['semester'], department=data['department'], student_strength=data['studentStrength']))
    db.session.commit()
    return jsonify({"m": "ok"}), 201

@app.route('/api/rooms', methods=['GET', 'POST'])
def manage_rooms():
    if request.method == 'GET':
        return jsonify([{'id': r.id, 'roomNumber': r.room_number, 'capacity': r.capacity, 'type': r.type, 'building': r.building} for r in Room.query.all()])
    data = request.json
    db.session.add(Room(id=data['id'], room_number=data['roomNumber'], capacity=data['capacity'], type=data['type'], building=data['building']))
    db.session.commit()
    return jsonify({"m": "ok"}), 201

@app.route('/api/timetable', methods=['GET', 'POST'])
def manage_timetable():
    if request.method == 'GET':
        return jsonify([{'id': e.id, 'day': e.day, 'slotIndex': e.slot_index, 'subjectId': e.subject_id, 'facultyId': e.faculty_id, 'roomId': e.room_id, 'classId': e.class_id, 'isLab': e.is_lab, 'isLocked': e.is_locked} for e in TimetableEntry.query.all()])
    data = request.json
    db.session.add(TimetableEntry(id=str(uuid.uuid4()), day=data['day'], slot_index=data['slotIndex'], subject_id=data['subjectId'], faculty_id=data['facultyId'], room_id=data['roomId'], class_id=data['classId'], is_lab=data.get('isLab', False), is_locked=True))
    db.session.commit()
    return jsonify({"m": "ok"}), 201

# --- DELETE ROUTES ---
@app.route('/api/faculty/<id>', methods=['DELETE'])
def delete_faculty(id):
    TimetableEntry.query.filter_by(faculty_id=id).delete()
    Faculty.query.filter_by(id=id).delete()
    db.session.commit()
    return jsonify({"success": True}), 200

@app.route('/api/subjects/<id>', methods=['DELETE'])
def delete_subject(id):
    TimetableEntry.query.filter_by(subject_id=id).delete()
    Subject.query.filter_by(id=id).delete()
    db.session.commit()
    return jsonify({"success": True}), 200

@app.route('/api/classes/<id>', methods=['DELETE'])
def delete_class(id):
    TimetableEntry.query.filter_by(class_id=id).delete()
    ClassSection.query.filter_by(id=id).delete()
    db.session.commit()
    return jsonify({"success": True}), 200

@app.route('/api/rooms/<id>', methods=['DELETE'])
def delete_room(id):
    TimetableEntry.query.filter_by(room_id=id).delete()
    Room.query.filter_by(id=id).delete()
    db.session.commit()
    return jsonify({"success": True}), 200

# --- ALGORITHMIC SCHEDULING ---
@app.route('/api/generate', methods=['POST'])
def generate_timetable():
    try:
        # 1. Fetch all production-scale data
        faculties = {f.id: f for f in Faculty.query.all()}
        subjects = Subject.query.all()
        rooms = Room.query.all()
        all_classes = ClassSection.query.all() # Now handles 16+ sections

        # 2. Reset Global State
        TimetableEntry.query.delete()
        db.session.commit()

        # GLOBAL CONFLICT REGISTRIES
        faculty_busy = {} # Tracks teacher across all sections
        room_busy = {}    # Tracks room across all sections
        class_busy = {}   # Tracks students' own schedule
        
        DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        BLOCKS = [(0, 1), (2, 3), (4, 5)] # 2-hour Lab blocks
        SINGLES = [0, 1, 2, 3, 4, 5]     # 1-hour Theory slots

        def get_k(d, s): return f"{d}-{s}"

        # 3. Process each section one by one
        for cls in all_classes:
            # Get subjects specific to this semester/section
            cls_subjects = [s for s in subjects if s.semester == cls.semester]
            
            # Labs are hardest to place, so we schedule them first
            cls_subjects.sort(key=lambda x: (x.type.lower() == 'lab'), reverse=True)

            for sub in cls_subjects:
                fac = faculties.get(sub.faculty_id)
                if not fac: continue

                is_lab = sub.type.lower() == 'lab'
                
                if is_lab:
                    needed = math.ceil(sub.credits / 2)
                    placed = 0
                    for day in DAYS:
                        if placed >= needed or day == "Monday": continue

                        for s1, s2 in BLOCKS:
                            k1, k2 = get_k(day, s1), get_k(day, s2)
                            
                            # GLOBAL CROSS-SECTION CHECK
                            if any(k in faculty_busy.get(fac.id, set()) for k in [k1, k2]): continue
                            if any(k in class_busy.get(cls.id, set()) for k in [k1, k2]): continue
                            
                            # Global Room Check
                            room = next((r for r in rooms if r.type.lower() == 'lab' and 
                                        all(get_k(day, s) not in room_busy.get(r.id, set()) for s in [s1, s2])), None)
                            
                            if room:
                                for s in [s1, s2]:
                                    db.session.add(TimetableEntry(day=day, slot_index=s, subject_id=sub.id, 
                                                   faculty_id=fac.id, room_id=room.id, class_id=cls.id, is_lab=True))
                                    faculty_busy.setdefault(fac.id, set()).add(get_k(day, s))
                                    class_busy.setdefault(cls.id, set()).add(get_k(day, s))
                                    room_busy.setdefault(room.id, set()).add(get_k(day, s))
                                placed += 1
                                break
                else:
                    # Theory Logic (with Global Checks)
                    placed = 0
                    for day in DAYS:
                        if placed >= sub.credits: break
                        for s in SINGLES:
                            k = get_k(day, s)
                            if k in faculty_busy.get(fac.id, set()) or k in class_busy.get(cls.id, set()): continue
                            
                            room = next((r for r in rooms if r.type.lower() == 'classroom' and 
                                        k not in room_busy.get(r.id, set())), None)
                            if room:
                                db.session.add(TimetableEntry(day=day, slot_index=s, subject_id=sub.id, 
                                               faculty_id=fac.id, room_id=room.id, class_id=cls.id, is_lab=False))
                                faculty_busy.setdefault(fac.id, set()).add(k)
                                class_busy.setdefault(cls.id, set()).add(k)
                                room_busy.setdefault(room.id, set()).add(k)
                                placed += 1
                                break

        db.session.commit()
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
if __name__ == '__main__':
    app.run(debug=True, port=5000)