import os
from flask import Flask, request, jsonify, session, send_from_directory, abort
from flask_cors import CORS
import oracledb as cx_Oracle
from datetime import datetime
from functools import wraps

app = Flask(__name__, static_folder=None)
app.secret_key = os.environ['FLASK_SECRET_KEY']
CORS(app, supports_credentials=True)

# Oracle Database Configuration
DB_CONFIG = {
    'user': os.environ['ORACLE_USER'],
    'password': os.environ['ORACLE_PASSWORD'],
    'dsn': os.environ['ORACLE_DSN'],
}

def get_db_connection():
    try:
        connection = cx_Oracle.connect(**DB_CONFIG)
        return connection
    except cx_Oracle.Error as error:
        print(f"Database connection error: {error}")
        return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'trainer_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

# ==================== AUTHENTICATION ====================

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    print(f"Login attempt for: {username}") # DEBUG

    conn = get_db_connection()
    if not conn: return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        # FIXED: Added UPPER() to handle case sensitivity
        query = "SELECT TrainerID, TrainerName FROM Trainer WHERE UPPER(UserName) = UPPER(:u) AND Password = :p"
        cursor.execute(query, {'u': username, 'p': password})
        result = cursor.fetchone()
        
        if result:
            session['trainer_id'] = result[0]
            session['trainer_name'] = result[1]
            print(f"Login success: {result[1]}") # DEBUG
            return jsonify({'success': True, 'trainer': {'id': result[0], 'name': result[1]}})
        else:
            print("Login failed: Invalid credentials") # DEBUG
            return jsonify({'error': 'Invalid credentials'}), 401
    except cx_Oracle.Error as e:
        print(f"SQL Error: {e}") # DEBUG
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT NVL(MAX(TrainerID), 0) + 1 FROM Trainer")
        new_id = cursor.fetchone()[0]
        
        query = "INSERT INTO Trainer (TrainerID, TrainerName, UserName, Password, Status, RegionID) VALUES (:id, :name, :uname, :pass, 'Beginner', 1)"
        cursor.execute(query, {
            'id': new_id,
            'name': data.get('fullname'),
            'uname': data.get('username'),
            'pass': data.get('password')
        })
        conn.commit()
        return jsonify({'success': True})
    except cx_Oracle.Error as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/auth/recover', methods=['POST'])
def recover_password():
    """Forgot Password logic - UPDATES password"""
    data = request.json
    print(f"Recovery attempt for: {data.get('username')}, Region: {data.get('region_id')}") # DEBUG
    
    conn = get_db_connection()
    if not conn: return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        # FIXED: Added UPPER() so 'Ash' matches 'ash'. 
        query = "UPDATE Trainer SET Password = :new_pass WHERE UPPER(UserName) = UPPER(:u) AND RegionID = :r"
        
        cursor.execute(query, {
            'new_pass': data.get('new_password'),
            'u': data.get('username'), 
            'r': data.get('region_id')
        })
        conn.commit()

        if cursor.rowcount > 0:
            print("Password updated successfully.") # DEBUG
            return jsonify({'success': True})
        else:
            print("Recovery failed: No match found.") # DEBUG
            return jsonify({'success': False, 'error': 'Identity verification failed. check Username/Region.'})
    except cx_Oracle.Error as e:
        conn.rollback()
        print(f"SQL Error: {e}") # DEBUG
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()

# ==================== TRAINER CRUD ====================

@app.route('/api/trainers/add', methods=['POST'])
@login_required
def add_trainer_manual():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({'error': 'DB Error'}), 500
    try:
        cursor = conn.cursor()
        query = "INSERT INTO Trainer (TrainerID, TrainerName, UserName, Password, Status, RegionID) VALUES (:id, :name, :uname, :pass, 'Manual', :reg)"
        cursor.execute(query, {
            'id': data.get('trainer_id'),
            'name': data.get('name'),
            'uname': data.get('username'),
            'pass': data.get('password'),
            'reg': data.get('region_id')
        })
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/trainers/update', methods=['PUT'])
@login_required
def update_trainer_manual():
    data = request.json
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "UPDATE Trainer SET TrainerName = :name, UserName = :uname, RegionID = :reg, Password = :pass WHERE TrainerID = :id"
        cursor.execute(query, {
            'id': data.get('trainer_id'),
            'name': data.get('name'),
            'uname': data.get('username'),
            'reg': data.get('region_id'),
            'pass': data.get('password')
        })
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/trainers/delete', methods=['DELETE'])
@login_required
def delete_trainer_manual():
    data = request.json
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if str(data.get('trainer_id')) == str(session.get('trainer_id')):
             return jsonify({'success': False, 'error': 'Cannot delete active account!'}), 400

        cursor.execute("DELETE FROM Trainer WHERE TrainerID = :id", {'id': data.get('trainer_id')})
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        if conn: conn.close()

# ==================== DATA & TRANSACTIONS ====================

@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def stats():
    conn = get_db_connection()
    if not conn: return jsonify({}), 500
    try:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM Pokemon")
        p_count = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM GymLeader")
        g_count = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM USER_TABLES")
        t_count = c.fetchone()[0]
        return jsonify({'total_pokemon': p_count, 'gym_count': g_count, 'total_tables': t_count, 'db_status': 'ACTIVE'})
    finally:
        if conn: conn.close()

@app.route('/api/pokemon', methods=['GET'])
def get_pokemon():
    search = request.args.get('search', '')
    conn = get_db_connection()
    try:
        c = conn.cursor()
        query = """
            SELECT p.NPNdex, sp.Name, p.Height, p.Weight, r.RegionName
            FROM Pokemon p
            JOIN StarterPokemon sp ON p.NPNdex = sp.NPNdex
            LEFT JOIN Region r ON p.RegionID = r.RegionID
            WHERE UPPER(sp.Name) LIKE UPPER(:s) OR TO_CHAR(p.NPNdex) LIKE :s
            ORDER BY p.NPNdex FETCH FIRST 50 ROWS ONLY
        """
        c.execute(query, {'s': f'%{search}%'})
        res = [{'npndex': r[0], 'name': r[1], 'height': r[2], 'weight': r[3], 'regionname': r[4]} for r in c]
        return jsonify(res)
    finally:
        if conn: conn.close()

@app.route('/api/tables/<table_name>', methods=['GET'])
def get_table(table_name):
    allowed = ['TRAINER', 'POKEMON', 'REGION', 'ITEM', 'POKEMONCAPTURES']
    if table_name.upper() not in allowed: return jsonify([]), 400
    conn = get_db_connection()
    try:
        c = conn.cursor()
        c.execute(f"SELECT * FROM {table_name.upper()}")
        cols = [d[0].lower() for d in c.description]
        return jsonify([dict(zip(cols, r)) for r in c])
    finally:
        if conn: conn.close()

@app.route('/api/transactions/capture', methods=['POST'])
@login_required
def capture_pokemon():
    """Capture Transaction"""
    data = request.json
    tid = session['trainer_id']
    conn = get_db_connection()
    if not conn: return jsonify({'error': 'DB Error'}), 500
    
    try:
        cursor = conn.cursor()
        item_id = data.get('item_id', 1)
        
        cursor.execute("SELECT ItemName FROM Item WHERE ItemID = :iid", {'iid': item_id})
        item_row = cursor.fetchone()
        item_name = item_row[0] if item_row else "Ball"

        query = """
            INSERT INTO PokemonCaptures (NPNdex, TrainerID, Quantity, init_capture_date)
            VALUES (:dex, :tid, 1, SYSDATE)
        """
        cursor.execute(query, {'dex': data['npndex'], 'tid': tid})
        conn.commit()
        
        return jsonify({
            'success': True,
            'output': [
                'INITIALIZING CAPTURE PROTOCOL...',
                f'THROWING {item_name.upper()}...',
                f'POKEMON #{data["npndex"]} CAUGHT!',
                f'SAVED TO INIT_CAPTURE_DATE: {datetime.now().strftime("%Y-%m-%d")}',
                'TRANSACTION COMMITTED TO ORACLE'
            ]
        })
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'output': ['CAPTURE FAILED', str(e)]}), 500
    finally:
        if conn: conn.close()

# Serve Static Files
@app.route('/')
def index(): return send_from_directory(app.root_path, 'index.html')
@app.route('/<path:path>')
def static_files(path):
    if path not in {'index.html', 'style.css', 'script.js'}:
        abort(404)
    return send_from_directory(app.root_path, path)

if __name__ == '__main__':
    app.run(host='127.0.0.1', debug=False, port=5000)  