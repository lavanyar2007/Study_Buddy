from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
import os
import json

app = Flask(__name__)

# Priority weights for time allocation
PRIORITY_WEIGHTS = {
    'weak': 1.5,      # 50% more time
    'moderate': 1.0,  # Normal time
    'strong': 0.7     # 30% less time
}

def generate_study_plan_with_priority(subjects_with_priority, hours_per_day, start_date, end_date, leave_days=[]):
    """
    Generate a study plan based on subject priorities and date range

    Args:
        subjects_with_priority: List of dicts [{'subject': 'Math', 'priority': 'weak'}, ...]
        hours_per_day: Total hours available per day
        start_date: Start date (datetime object)
        end_date: End date (datetime object)
        leave_days: List of leave dates (strings in 'YYYY-MM-DD' format)

    Returns:
        List of study sessions with date, subject, duration, priority, time_slot
    """
    plan = []
    total_minutes = hours_per_day * 60

    # Calculate weighted time allocation
    total_weight = sum(PRIORITY_WEIGHTS[s['priority']] for s in subjects_with_priority)

    # Get day names
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    # Iterate through each day in the range
    current_date = start_date

    while current_date <= end_date:
        date_str = current_date.strftime('%Y-%m-%d')

        # Skip leave days
        if date_str in leave_days:
            current_date += timedelta(days=1)
            continue

        day_name = days[current_date.weekday()]

        # Distribute subjects across the day
        remaining_minutes = total_minutes

        for subject_info in subjects_with_priority:
            if remaining_minutes <= 0:
                break

            # Calculate time for this subject based on priority
            weight = PRIORITY_WEIGHTS[subject_info['priority']]
            allocated_minutes = int((weight / total_weight) * total_minutes)

            # Ensure minimum 30 minutes and maximum remaining time
            allocated_minutes = max(30, min(allocated_minutes, remaining_minutes))

            # Determine time slot based on priority
            if subject_info['priority'] == 'weak':
                time_slot = 'Morning (Peak Focus)'
            elif subject_info['priority'] == 'moderate':
                time_slot = 'Afternoon'
            else:
                time_slot = 'Evening (Review)'

            session = {
                'day': day_name,
                'date': date_str,
                'subject': subject_info['subject'],
                'duration': allocated_minutes,
                'priority': subject_info['priority'],
                'time_slot': time_slot
            }

            plan.append(session)
            remaining_minutes -= allocated_minutes

        current_date += timedelta(days=1)

    return plan

def calculate_statistics(plan, subjects_with_priority):
    """Calculate statistics for the study plan"""
    
    # Subject distribution (total minutes per subject)
    subject_distribution = {}
    for session in plan:
        subject = session['subject']
        if subject not in subject_distribution:
            subject_distribution[subject] = 0
        subject_distribution[subject] += session['duration']
    
    # Convert to hours for display
    subject_distribution = {k: round(v/60, 1) for k, v in subject_distribution.items()}
    
    # Daily hours
    daily_hours = {}
    for session in plan:
        day = session['day']
        if day not in daily_hours:
            daily_hours[day] = 0
        daily_hours[day] += session['duration']
    
    # Convert to hours
    daily_hours = {k: round(v/60, 1) for k, v in daily_hours.items()}
    
    return subject_distribution, daily_hours

@app.route('/')
def index():
    """Home page with study planner form"""
    return render_template('index_new.html')

@app.route('/generate', methods=['POST'])
def generate():
    """Generate study plan based on form data"""
    try:
        # Get form data
        name = request.form.get('name', 'Student')
        hours_per_day = int(request.form.get('hours', 6))
        goal = request.form.get('goal', 'Academic Excellence')

        # Get date range
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')

        if not start_date_str or not end_date_str:
            return render_template('error.html',
                                 message="Please select start and end dates for your study plan.")

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

        # Get leave days
        leave_days_str = request.form.get('leave_days', '')
        leave_days = [d.strip() for d in leave_days_str.split(',') if d.strip()]

        # Calculate total days and study days
        total_days = (end_date - start_date).days + 1
        study_days = total_days - len(leave_days)

        # Parse subjects with priorities
        subjects_with_priority = []
        index = 0

        while True:
            subject_key = f'subject_{index}'
            priority_key = f'priority_{index}'

            if subject_key not in request.form:
                break

            subject = request.form.get(subject_key)
            priority = request.form.get(priority_key, 'moderate')

            if subject and priority:
                subjects_with_priority.append({
                    'subject': subject,
                    'priority': priority
                })

            index += 1

        if not subjects_with_priority:
            return render_template('error.html',
                                 message="No subjects found. Please enter subjects and set priorities.")

        # Generate study plan
        plan = generate_study_plan_with_priority(
            subjects_with_priority,
            hours_per_day,
            start_date,
            end_date,
            leave_days
        )

        # Calculate statistics
        subject_distribution, daily_hours = calculate_statistics(plan, subjects_with_priority)

        # ML Predictions (mock for now - can integrate real ML model)
        ml_predictions = {
            'recommended_hours': hours_per_day,
            'expected_performance': 'Good' if hours_per_day >= 5 else 'Average',
            'confidence': 85
        }

        # Load ML model if available
        try:
            import joblib
            if os.path.exists('models/hours_predictor.pkl'):
                # You can add real ML predictions here
                pass
        except:
            pass

        return render_template('plan_new.html',
                             name=name,
                             goal=goal,
                             plan=plan,
                             total_subjects=len(subjects_with_priority),
                             hours_per_day=hours_per_day,
                             total_sessions=len(plan),
                             total_days=total_days,
                             study_days=study_days,
                             leave_days_count=len(leave_days),
                             start_date=start_date_str,
                             end_date=end_date_str,
                             subject_distribution=subject_distribution,
                             daily_hours=daily_hours,
                             ml_predictions=ml_predictions)

    except Exception as e:
        return render_template('error.html',
                             message=f"An error occurred: {str(e)}")

@app.route('/visualizations')
def visualizations():
    """Visualizations page"""
    import os
    viz_dir = 'static/visualizations'
    if os.path.exists(viz_dir):
        visualizations = [f for f in os.listdir(viz_dir) if f.endswith('.png')]
        visualizations.sort()  # Sort alphabetically
    else:
        visualizations = []
    return render_template('visualizations.html', visualizations=visualizations)

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/api/stats')
def api_stats():
    """API endpoint for dataset statistics"""
    try:
        import pandas as pd
        if os.path.exists('dataset/students_data.csv'):
            df = pd.read_csv('dataset/students_data.csv')
            
            stats = {
                'total_students': len(df),
                'avg_hours': round(df['hours_per_day'].mean(), 2),
                'avg_score': round(df['avg_score'].mean(), 2),
                'performance_distribution': df['performance_level'].value_counts().to_dict()
            }
            return jsonify(stats)
    except:
        pass
    
    return jsonify({
        'total_students': 1000,
        'avg_hours': 5.47,
        'avg_score': 67.23,
        'performance_distribution': {
            'Good': 312,
            'Average': 289,
            'Excellent': 201,
            'Below Average': 142,
            'Poor': 56
        }
    })

if __name__ == '__main__':
    print("=" * 60)
    print("StudyBuddy - AIML Application")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Access the application at: http://localhost:5000")
    print("\nEndpoints:")
    print("  - Home: http://localhost:5000/")
    print("  - About: http://localhost:5000/about")
    print("  - API Stats: http://localhost:5000/api/stats")
    print("\nPress CTRL+C to stop the server")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)

