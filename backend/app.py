from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os
""" author = Sundara Bharathi"""

app = Flask(__name__)

# Enable CORS for all routes to allow frontend to communicate
CORS(app, resources={r"/api/*": {"origins": "*"}})

# MySQL Database Configuration
# Use environment variable if available (Docker), otherwise use localhost
database_url = os.getenv('DATABASE_URL', 'mysql+pymysql://root:passw0rd@localhost:3309/app_db?charset=utf8mb4')
app.config['SQLALCHEMY_DATABASE_URI'] = database_url

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)


# ==================== DATABASE MODELS ====================
class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='pending')  # pending, in_progress, completed
    # ML Priority fields
    priority = db.Column(db.String(20), default=None)  # User-set: Low, Medium, High
    predicted_priority = db.Column(db.String(20), default=None)  # ML prediction
    priority_confidence = db.Column(db.Float, default=None)  # Confidence score (0-1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'predicted_priority': self.predicted_priority,
            'priority_confidence': self.priority_confidence,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }


# ==================== CRUD ROUTES ====================

# CREATE - Add a new task
@app.route('/api/tasks', methods=['POST'])
def create_task():
    try:
        data = request.get_json()

        if not data or not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400

        new_task = Task(
            title=data.get('title'),
            description=data.get('description', ''),
            status=data.get('status', 'pending'),
            priority=data.get('priority')  # User can set priority manually
        )

        # Auto-predict priority if not manually set and auto_predict is enabled
        if data.get('auto_predict', True) and not new_task.priority:
            try:
                from ml import predictor
                result = predictor.predict(new_task.title, new_task.description or '')
                new_task.predicted_priority = result['priority']
                new_task.priority_confidence = result['confidence']
            except Exception as ml_error:
                # Log but don't fail task creation if ML prediction fails
                app.logger.warning(f"ML prediction failed: {ml_error}")

        db.session.add(new_task)
        db.session.commit()

        return jsonify({
            'message': 'Task created successfully',
            'task': new_task.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# READ - Get all tasks
@app.route('/api/tasks', methods=['GET'])
def get_all_tasks():
    try:
        tasks = Task.query.all()
        return jsonify({
            'message': 'Tasks retrieved successfully',
            'count': len(tasks),
            'tasks': [task.to_dict() for task in tasks]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# READ - Get a single task by ID
@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    try:
        task = Task.query.get(task_id)

        if not task:
            return jsonify({'error': 'Task not found'}), 404

        return jsonify({
            'message': 'Task retrieved successfully',
            'task': task.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# UPDATE - Update a task
@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    try:
        task = Task.query.get(task_id)

        if not task:
            return jsonify({'error': 'Task not found'}), 404

        data = request.get_json()

        # Update only provided fields
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'status' in data:
            task.status = data['status']
        if 'priority' in data:
            task.priority = data['priority']

        db.session.commit()

        return jsonify({
            'message': 'Task updated successfully',
            'task': task.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# DELETE - Delete a task
@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    try:
        task = Task.query.get(task_id)

        if not task:
            return jsonify({'error': 'Task not found'}), 404

        db.session.delete(task)
        db.session.commit()

        return jsonify({
            'message': 'Task deleted successfully',
            'task_id': task_id
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ==================== ORIGINAL ROUTES ====================

@app.route('/')
def home():
    return jsonify({'message': 'Welcome to Task Manager API', 'status': 'running'})


@app.route('/hello')
def hello():
    return jsonify({'message': 'Hello , World !'})


# ==================== ML PREDICTION ROUTES ====================

@app.route('/api/predict-priority', methods=['POST'])
def predict_priority():
    """
    Predict priority for given task text.

    Request Body:
        {
            "title": "Task title",
            "description": "Optional description"
        }

    Response:
        {
            "predicted_priority": "High",
            "confidence": 0.85,
            "probabilities": {"Low": 0.05, "Medium": 0.10, "High": 0.85}
        }
    """
    try:
        data = request.get_json()

        if not data or not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400

        from ml import predictor
        result = predictor.predict(
            data.get('title'),
            data.get('description', '')
        )

        return jsonify(result), 200
    except FileNotFoundError as e:
        return jsonify({
            'error': 'ML model not trained yet',
            'details': str(e)
        }), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/<int:task_id>/predict', methods=['POST'])
def predict_task_priority(task_id):
    """
    Predict and optionally save priority for an existing task.

    Query Parameters:
        save=true : Save the prediction to the task
    """
    try:
        task = Task.query.get(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404

        from ml import predictor
        result = predictor.predict(task.title, task.description or '')

        # Save prediction if requested
        save_prediction = request.args.get('save', 'false').lower() == 'true'
        if save_prediction:
            task.predicted_priority = result['priority']
            task.priority_confidence = result['confidence']
            db.session.commit()

        return jsonify({
            'task_id': task_id,
            'prediction': result,
            'saved': save_prediction
        }), 200
    except FileNotFoundError as e:
        return jsonify({
            'error': 'ML model not trained yet',
            'details': str(e)
        }), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/ml/status', methods=['GET'])
def ml_status():
    """
    Check if ML model is loaded and ready.

    Response:
        {
            "model_loaded": true,
            "model_info": "Naive Bayes with TF-IDF"
        }
    """
    try:
        from ml import predictor
        is_loaded = predictor.is_model_loaded()

        # Try to load if not loaded
        if not is_loaded:
            try:
                predictor.load_model()
                is_loaded = True
            except FileNotFoundError:
                is_loaded = False

        return jsonify({
            'model_loaded': is_loaded,
            'model_info': 'Multinomial Naive Bayes with TF-IDF vectorization' if is_loaded else 'Model not trained'
        }), 200
    except Exception as e:
        return jsonify({
            'model_loaded': False,
            'error': str(e)
        }), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created successfully!")
    # Run in debug mode only if not in production (Docker environment)
    debug_mode = os.getenv('FLASK_ENV') == 'development'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
