from flask import Flask, request, jsonify, send_from_directory
import cx_Oracle
import os

app = Flask(__name__, static_folder='../frontend/assets', template_folder='../frontend')

# Oracle database connection
try:
    cx_Oracle.init_oracle_client(lib_dir=r"C:\Users\rupak nadhan s s\Downloads\instantclient-basic-windows.x64-21.17.0.0.0dbru\instantclient_21_17")
  # Update this path
    dsn = cx_Oracle.makedsn("localhost", 1521, service_name="XE")  # Updated service name to 'XE'
    connection = cx_Oracle.connect(user="system", password="rupak2005", dsn=dsn)
    print("Connected to Oracle Database successfully.")
    print(f"Connected to schema: {connection.username}")
except cx_Oracle.DatabaseError as e:
    error, = e.args
    print(f"Failed to connect to Oracle Database: {error.message}")
    exit(1)

@app.route('/')
def serve_index():
    return send_from_directory(app.template_folder, 'index.html')

@app.route('/assets/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

@app.route('/tasks', methods=['GET'])
def get_tasks():
    print("GET /tasks called")  # Debug log
    try:
        cursor = connection.cursor()
        print(f"Connected to schema: {connection.username}")  # Debug log for schema
        cursor.execute("SELECT * FROM system.tasks")  # Replace 'system' with the actual schema name
        tasks = [
            {
                "id": row[0],
                "description": row[1],
                "start_date": row[2],
                "end_date": row[3],
                "priority": row[4],
                "completed": bool(row[5])
            }
            for row in cursor.fetchall()
        ]
        cursor.close()
        return jsonify(tasks)
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error: {error.message}")  # Log the error
        return jsonify({"error": "Database error occurred"}), 500

@app.route('/tasks', methods=['POST'])
def add_task():
    print("POST /tasks called")  # Debug log
    data = request.json
    print(f"Received data: {data}")  # Debug log for received data
    try:
        cursor = connection.cursor()
        task_id_var = cursor.var(cx_Oracle.NUMBER)
        print("Executing INSERT query...")  # Debug log
        cursor.execute(
            """
            INSERT INTO system.tasks (description, start_date, end_date, priority, completed)
            VALUES (:1, TO_DATE(:2, 'YYYY-MM-DD'), TO_DATE(:3, 'YYYY-MM-DD'), :4, :5)
            RETURNING id INTO :6
            """,
            (data['description'], data['start_date'], data['end_date'], data['priority'], int(data['completed']), task_id_var)
        )
        task_id = task_id_var.getvalue()[0]  # Fetch the inserted task ID
        print(f"Inserted task with ID: {task_id}")  # Debug log for inserted task ID
        connection.commit()  # Commit the transaction
        cursor.close()
        return jsonify({
            "id": task_id,
            "description": data['description'],
            "start_date": data['start_date'],
            "end_date": data['end_date'],
            "priority": data['priority'],
            "completed": data['completed']
        }), 201
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error: {error.message}")  # Log the error
        return jsonify({"error": "Database error occurred"}), 500

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    print(f"PUT /tasks/{task_id} called")  # Debug log
    data = request.json
    print(f"Received data for update: {data}")  # Debug log for received data
    try:
        # Validate required fields
        required_fields = ['description', 'start_date', 'end_date', 'priority', 'completed']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400

        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE tasks
            SET description=:1, start_date=TO_DATE(:2, 'YYYY-MM-DD'), end_date=TO_DATE(:3, 'YYYY-MM-DD'),
                priority=:4, completed=:5
            WHERE id=:6
            """,
            (data['description'], data['start_date'], data['end_date'], data['priority'], int(data['completed']), task_id)
        )
        connection.commit()
        cursor.close()
        return jsonify({"message": "Task updated successfully"})
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error: {error.message}")  # Log the error
        return jsonify({"error": "Database error occurred"}), 500

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    print(f"DELETE /tasks/{task_id} called")  # Debug log
    cursor = connection.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=:1", (task_id,))
    connection.commit()
    cursor.close()
    return jsonify({"message": "Task deleted successfully"})

@app.route('/bookings', methods=['GET'])
def get_bookings():
    try:
        cursor = connection.cursor()
        print("Executing SELECT query for bookings...")  # Debug log
        cursor.execute("SELECT id, name, phone, checkin, checkout FROM bookings")
        rows = cursor.fetchall()
        cursor.close()

        if not rows:
            print("No bookings found.")  # Debug log
            return jsonify([])  # Return an empty list if no bookings are found

        bookings = [
            {
                "id": row[0],
                "name": row[1],
                "phone": row[2],
                "checkin": row[3].strftime('%Y-%m-%d'),
                "checkout": row[4].strftime('%Y-%m-%d')
            }
            for row in rows
        ]
        print(f"Retrieved bookings: {bookings}")  # Debug log
        return jsonify(bookings)
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error during GET /bookings: {error.message}")
        return jsonify({"error": f"Database error: {error.message}"}), 500

@app.route('/bookings', methods=['POST'])
def add_booking():
    data = request.json
    print(f"POST /bookings called with data: {data}")  # Debug log
    try:
        # Validate required fields
        required_fields = ['name', 'phone', 'checkin', 'checkout']
        for field in required_fields:
            if field not in data:
                print(f"Missing field: {field}")  # Debug log
                return jsonify({"error": f"Missing field: {field}"}), 400

        # Validate phone number
        if not data['phone'].isdigit() or len(data['phone']) != 10:
            print("Invalid phone number")  # Debug log
            return jsonify({"error": "Phone number must be exactly 10 digits."}), 400

        # Validate check-in and check-out dates
        if data['checkout'] <= data['checkin']:
            print("Invalid check-in/check-out dates")  # Debug log
            return jsonify({"error": "Check-out date must be after check-in date."}), 400

        cursor = connection.cursor()
        print("Executing INSERT query for bookings...")  # Debug log
        query = """
            INSERT INTO bookings (name, phone, checkin, checkout)
            VALUES (:1, :2, TO_DATE(:3, 'YYYY-MM-DD'), TO_DATE(:4, 'YYYY-MM-DD'))
            RETURNING id INTO :5
        """
        booking_id_var = cursor.var(cx_Oracle.NUMBER)
        cursor.execute(
            query,
            (data['name'], data['phone'], data['checkin'], data['checkout'], booking_id_var)
        )
        connection.commit()  # Commit the transaction
        booking_id = booking_id_var.getvalue()[0]  # Fetch the generated booking ID
        cursor.close()
        print(f"Booking added successfully with ID: {booking_id}")  # Debug log
        return jsonify({
            "id": booking_id,
            "name": data['name'],
            "phone": data['phone'],
            "checkin": data['checkin'],
            "checkout": data['checkout']
        }), 201
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error during POST /bookings: {error.message}")
        return jsonify({"error": f"Database error: {error.message}"}), 500
    except Exception as e:
        print(f"Unexpected error during POST /bookings: {str(e)}")
        return jsonify({"error": "An unexpected error occurred."}), 500

@app.route('/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM system.bookings WHERE id = :1", (booking_id,))
        row = cursor.fetchone()
        cursor.close()

        if row:
            booking = {
                "id": row[0],
                "name": row[1],
                "phone": row[2],
                "checkin": row[3].strftime('%Y-%m-%d'),
                "checkout": row[4].strftime('%Y-%m-%d')
            }
            return jsonify(booking)
        else:
            return jsonify({"error": "Booking not found"}), 404
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error: {error.message}")
        return jsonify({"error": "Database error occurred"}), 500

@app.route('/bookings/<int:booking_id>', methods=['PUT'])
def update_booking(booking_id):
    data = request.json
    print(f"PUT /bookings/{booking_id} called with data: {data}")  # Debug log
    try:
        # Validate required fields
        required_fields = ['name', 'phone', 'checkin', 'checkout']
        for field in required_fields:
            if field not in data:
                print(f"Missing field: {field}")  # Debug log
                return jsonify({"error": f"Missing field: {field}"}), 400

        # Validate phone number
        if not data['phone'].isdigit() or len(data['phone']) != 10:
            print("Invalid phone number")  # Debug log
            return jsonify({"error": "Phone number must be exactly 10 digits."}), 400

        # Validate check-in and check-out dates
        if data['checkout'] <= data['checkin']:
            print("Invalid check-in/check-out dates")  # Debug log
            return jsonify({"error": "Check-out date must be after check-in date."}), 400

        cursor = connection.cursor()
        print("Executing UPDATE query for bookings...")  # Debug log
        query = """
            UPDATE bookings
            SET name = :1, phone = :2, checkin = TO_DATE(:3, 'YYYY-MM-DD'), checkout = TO_DATE(:4, 'YYYY-MM-DD')
            WHERE id = :5
        """
        cursor.execute(
            query,
            (data['name'], data['phone'], data['checkin'], data['checkout'], booking_id)
        )
        connection.commit()  # Commit the transaction
        cursor.close()
        print(f"Booking with ID {booking_id} updated successfully.")  # Debug log
        return jsonify({"message": "Booking updated successfully."})
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error during PUT /bookings/{booking_id}: {error.message}")
        return jsonify({"error": f"Database error: {error.message}"}), 500
    except Exception as e:
        print(f"Unexpected error during PUT /bookings/{booking_id}: {str(e)}")
        return jsonify({"error": "An unexpected error occurred."}), 500

@app.route('/bookings/<int:booking_id>', methods=['DELETE'])
def delete_booking(booking_id):
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM bookings WHERE id = :1", (booking_id,))
        connection.commit()
        cursor.close()
        print(f"Booking with ID {booking_id} deleted successfully.")  # Debug log
        return jsonify({"message": "Booking deleted successfully"})
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error during DELETE /bookings/{booking_id}: {error.message}")
        return jsonify({"error": f"Database error: {error.message}"}), 500

@app.route('/test-db', methods=['GET'])
def test_db():
    """Test database connection and query execution."""
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT 1 FROM DUAL")  # Test query
        result = cursor.fetchone()
        cursor.close()
        return jsonify({"message": "Database connection is active", "result": result[0]})
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Database error during test: {error.message}")
        return jsonify({"error": f"Database error: {error.message}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
