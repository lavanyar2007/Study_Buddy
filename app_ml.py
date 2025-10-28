"""
StudyBuddy - Pure AIML Flask Application
No database required - uses ML models for predictions
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from ai_logic import StudyPlanGenerator
from ml_model import StudyBuddyMLModel
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'studybuddy-aiml-secret-key-2025'

# Initialize AI components
ai_generator = StudyPlanGenerator()
ml_model = StudyBuddyMLModel()

# Load ML models if available
try:
    if os.path.exists('models'):
        ml_model.load_models()
        print("✓ ML models loaded successfully")
    else:
        print("⚠ ML models not found. Run 'python train_model.py' first.")
except Exception as e:
    print(f"⚠ Could not load ML models: {e}")


@app.route('/')
def home():
    """Home page with study planner form"""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate_plan():
    """Generate personalized study plan using AI"""
    try:
        # Get form data
        name = request.form.get('name', '').strip()
        subjects_input = request.form.get('subjects', '').strip()
        hours = request.form.get('hours', '').strip()
        goal = request.form.get('goal', '').strip()
        
        # Validation
        if not all([name, subjects_input, hours, goal]):
            return render_template('index.html', 
                                 error="All fields are required!")
        
        # Parse subjects
        subjects = [s.strip() for s in subjects_input.split(',') if s.strip()]
        
        if not subjects:
            return render_template('index.html',
                                 error="Please enter at least one subject!")
        
        # Validate hours
        try:
            hours_float = float(hours)
            if hours_float < 1 or hours_float > 24:
                return render_template('index.html',
                                     error="Hours must be between 1 and 24!")
        except ValueError:
            return render_template('index.html',
                                 error="Invalid hours value!")
        
        # Generate study plan using AI
        study_plan = ai_generator.generate_study_plan(subjects, hours_float)
        
        # Get statistics
        stats = ai_generator.get_study_statistics(study_plan)
        
        # ML Predictions (if model is loaded)
        ml_predictions = None
        if ml_model.is_trained:
            try:
                # Prepare student data for ML prediction
                student_data = {
                    'age': 17,  # Default value
                    'num_subjects': len(subjects),
                    'grade_level': '12th',  # Default
                    'study_pattern': 'Mixed',
                    'goal': goal,
                    'session_duration': 60,
                    'break_frequency': 30,
                    'distraction_level': 5,
                    'environment': 'Home',
                    'uses_digital_tools': True,
                    'hours_per_day': hours_float
                }
                
                # Get ML predictions
                predicted_hours = ml_model.predict_study_hours(student_data)
                performance, confidence = ml_model.predict_performance(student_data)
                
                ml_predictions = {
                    'recommended_hours': predicted_hours,
                    'expected_performance': performance,
                    'confidence': round(confidence, 1)
                }
            except Exception as e:
                print(f"ML prediction error: {e}")
                ml_predictions = None
        
        # Render plan page
        return render_template('plan.html',
                             name=name,
                             subjects=', '.join(subjects),
                             hours=hours_float,
                             goal=goal,
                             study_plan=study_plan,
                             stats=stats,
                             ml_predictions=ml_predictions,
                             generated_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
    except Exception as e:
        return render_template('index.html',
                             error=f"An error occurred: {str(e)}")


@app.route('/visualizations')
def visualizations():
    """Show data visualizations"""
    viz_dir = 'static/visualizations'
    
    if not os.path.exists(viz_dir):
        return render_template('error.html',
                             message="Visualizations not found. Run 'python train_model.py' first.")
    
    # Get all visualization files
    viz_files = [f for f in os.listdir(viz_dir) if f.endswith('.png')]
    
    return render_template('visualizations.html', visualizations=viz_files)


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for ML predictions"""
    if not ml_model.is_trained:
        return jsonify({
            'error': 'ML model not loaded. Run training first.'
        }), 400
    
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['num_subjects', 'hours_per_day']
        if not all(field in data for field in required_fields):
            return jsonify({
                'error': 'Missing required fields'
            }), 400
        
        # Make predictions
        predicted_hours = ml_model.predict_study_hours(data)
        performance, confidence = ml_model.predict_performance(data)
        
        return jsonify({
            'predicted_hours': predicted_hours,
            'expected_performance': performance,
            'confidence': round(confidence, 1)
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


@app.route('/api/stats')
def api_stats():
    """API endpoint for dataset statistics"""
    try:
        import pandas as pd
        
        if not os.path.exists('dataset/students_data.csv'):
            return jsonify({
                'error': 'Dataset not found'
            }), 404
        
        df = pd.read_csv('dataset/students_data.csv')
        
        stats = {
            'total_students': len(df),
            'avg_hours': round(df['hours_per_day'].mean(), 2),
            'avg_score': round(df['avg_score'].mean(), 2),
            'performance_distribution': df['performance_level'].value_counts().to_dict(),
            'study_pattern_distribution': df['study_pattern'].value_counts().to_dict()
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


@app.route('/about')
def about():
    """About page with project information"""
    return render_template('about.html')


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('error.html',
                         message="Page not found"), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return render_template('error.html',
                         message="Internal server error"), 500


if __name__ == '__main__':
    print("=" * 60)
    print("StudyBuddy - AIML Application")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Access the application at: http://localhost:5000")
    print("\nEndpoints:")
    print("  - Home: http://localhost:5000/")
    print("  - Visualizations: http://localhost:5000/visualizations")
    print("  - API Stats: http://localhost:5000/api/stats")
    print("\nPress CTRL+C to stop the server")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)

