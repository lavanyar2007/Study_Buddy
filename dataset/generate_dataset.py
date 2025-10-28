"""
Dataset Generator for StudyBuddy AIML Project
Generates realistic student study data for machine learning training
"""

import csv
import random
from datetime import datetime, timedelta
import os

class StudyDatasetGenerator:
    """Generate realistic study data for ML training"""
    
    SUBJECTS = [
        'Mathematics', 'Physics', 'Chemistry', 'Biology', 'English',
        'History', 'Geography', 'Computer Science', 'Economics', 'Psychology'
    ]
    
    GOALS = [
        'Pass exams', 'Score 90%+', 'University entrance', 'Improve grades',
        'Master concepts', 'Competitive exams', 'Semester preparation'
    ]
    
    STUDY_PATTERNS = ['Morning', 'Afternoon', 'Evening', 'Night', 'Mixed']
    
    PERFORMANCE_LEVELS = ['Excellent', 'Good', 'Average', 'Below Average', 'Poor']
    
    def __init__(self, num_students=1000):
        """Initialize dataset generator"""
        self.num_students = num_students
        self.dataset = []
        
    def generate_student_data(self, student_id):
        """Generate data for a single student"""
        # Student demographics
        age = random.randint(15, 25)
        grade_level = random.choice(['9th', '10th', '11th', '12th', 'College'])
        
        # Study preferences
        num_subjects = random.randint(3, 7)
        subjects = random.sample(self.SUBJECTS, num_subjects)
        
        # Study hours (realistic distribution)
        if grade_level in ['11th', '12th', 'College']:
            hours_per_day = round(random.uniform(4, 10), 1)
        else:
            hours_per_day = round(random.uniform(2, 6), 1)
        
        # Study pattern
        study_pattern = random.choice(self.STUDY_PATTERNS)
        
        # Goal
        goal = random.choice(self.GOALS)
        
        # Performance metrics (influenced by study hours)
        if hours_per_day >= 7:
            performance = random.choice(['Excellent', 'Good', 'Good'])
            avg_score = random.randint(80, 100)
        elif hours_per_day >= 5:
            performance = random.choice(['Good', 'Average', 'Good'])
            avg_score = random.randint(65, 85)
        elif hours_per_day >= 3:
            performance = random.choice(['Average', 'Good', 'Below Average'])
            avg_score = random.randint(50, 75)
        else:
            performance = random.choice(['Below Average', 'Average', 'Poor'])
            avg_score = random.randint(35, 60)
        
        # Consistency score (0-100)
        consistency = random.randint(40, 100)
        
        # Completion rate (percentage of planned study completed)
        completion_rate = random.randint(50, 100)
        
        # Preferred study duration per session
        session_duration = random.choice([30, 45, 60, 90, 120])
        
        # Break frequency (minutes between breaks)
        break_frequency = random.choice([25, 30, 45, 50, 60])
        
        # Distraction level (1-10)
        distraction_level = random.randint(1, 10)
        
        # Study environment
        environment = random.choice(['Home', 'Library', 'Cafe', 'School', 'Mixed'])
        
        # Device usage
        uses_digital_tools = random.choice([True, False])
        
        # Retention rate (how much is remembered)
        retention_rate = random.randint(40, 95)
        
        return {
            'student_id': student_id,
            'age': age,
            'grade_level': grade_level,
            'num_subjects': num_subjects,
            'subjects': ', '.join(subjects),
            'hours_per_day': hours_per_day,
            'study_pattern': study_pattern,
            'goal': goal,
            'performance_level': performance,
            'avg_score': avg_score,
            'consistency_score': consistency,
            'completion_rate': completion_rate,
            'session_duration': session_duration,
            'break_frequency': break_frequency,
            'distraction_level': distraction_level,
            'environment': environment,
            'uses_digital_tools': uses_digital_tools,
            'retention_rate': retention_rate
        }
    
    def generate_weekly_logs(self, student_id, weeks=4):
        """Generate weekly study logs for a student"""
        logs = []
        base_hours = round(random.uniform(3, 8), 1)
        
        for week in range(1, weeks + 1):
            for day in range(1, 8):  # 7 days
                # Add variation to daily hours
                daily_hours = max(0, base_hours + random.uniform(-2, 2))
                daily_hours = round(daily_hours, 1)
                
                # Subject studied
                subject = random.choice(self.SUBJECTS)
                
                # Actual vs planned
                planned_hours = round(daily_hours + random.uniform(-1, 1), 1)
                
                # Focus score (1-10)
                focus_score = random.randint(3, 10)
                
                # Topics covered
                topics_covered = random.randint(1, 5)
                
                # Practice problems solved
                problems_solved = random.randint(0, 50)
                
                logs.append({
                    'student_id': student_id,
                    'week': week,
                    'day': day,
                    'subject': subject,
                    'planned_hours': planned_hours,
                    'actual_hours': daily_hours,
                    'focus_score': focus_score,
                    'topics_covered': topics_covered,
                    'problems_solved': problems_solved
                })
        
        return logs
    
    def generate_complete_dataset(self):
        """Generate complete dataset with students and logs"""
        print(f"Generating dataset for {self.num_students} students...")
        
        students_data = []
        weekly_logs_data = []
        
        for i in range(1, self.num_students + 1):
            # Generate student profile
            student = self.generate_student_data(i)
            students_data.append(student)
            
            # Generate weekly logs
            logs = self.generate_weekly_logs(i, weeks=4)
            weekly_logs_data.extend(logs)
            
            if i % 100 == 0:
                print(f"Generated {i}/{self.num_students} students...")
        
        self.students_data = students_data
        self.weekly_logs_data = weekly_logs_data
        
        print("Dataset generation complete!")
        return students_data, weekly_logs_data
    
    def save_to_csv(self, output_dir='dataset'):
        """Save datasets to CSV files"""
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Save students data
        students_file = os.path.join(output_dir, 'students_data.csv')
        with open(students_file, 'w', newline='', encoding='utf-8') as f:
            if self.students_data:
                writer = csv.DictWriter(f, fieldnames=self.students_data[0].keys())
                writer.writeheader()
                writer.writerows(self.students_data)
        print(f"Saved students data to {students_file}")
        
        # Save weekly logs
        logs_file = os.path.join(output_dir, 'weekly_study_logs.csv')
        with open(logs_file, 'w', newline='', encoding='utf-8') as f:
            if self.weekly_logs_data:
                writer = csv.DictWriter(f, fieldnames=self.weekly_logs_data[0].keys())
                writer.writeheader()
                writer.writerows(self.weekly_logs_data)
        print(f"Saved weekly logs to {logs_file}")
        
        # Generate summary statistics
        self.generate_summary(output_dir)
    
    def generate_summary(self, output_dir):
        """Generate dataset summary statistics"""
        summary_file = os.path.join(output_dir, 'dataset_summary.txt')
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("StudyBuddy Dataset Summary\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"Total Students: {len(self.students_data)}\n")
            f.write(f"Total Study Logs: {len(self.weekly_logs_data)}\n\n")
            
            # Calculate statistics
            avg_hours = sum(s['hours_per_day'] for s in self.students_data) / len(self.students_data)
            avg_score = sum(s['avg_score'] for s in self.students_data) / len(self.students_data)
            avg_consistency = sum(s['consistency_score'] for s in self.students_data) / len(self.students_data)
            
            f.write(f"Average Study Hours/Day: {avg_hours:.2f}\n")
            f.write(f"Average Score: {avg_score:.2f}%\n")
            f.write(f"Average Consistency: {avg_consistency:.2f}%\n\n")
            
            # Performance distribution
            f.write("Performance Distribution:\n")
            perf_counts = {}
            for s in self.students_data:
                perf = s['performance_level']
                perf_counts[perf] = perf_counts.get(perf, 0) + 1
            
            for perf, count in sorted(perf_counts.items()):
                percentage = (count / len(self.students_data)) * 100
                f.write(f"  {perf}: {count} ({percentage:.1f}%)\n")
            
            f.write("\n" + "=" * 60 + "\n")
        
        print(f"Saved summary to {summary_file}")


def main():
    """Main function to generate dataset"""
    print("=" * 60)
    print("StudyBuddy Dataset Generator")
    print("=" * 60)
    print()
    
    # Generate dataset
    generator = StudyDatasetGenerator(num_students=1000)
    generator.generate_complete_dataset()
    generator.save_to_csv()
    
    print("\n" + "=" * 60)
    print("Dataset generation completed successfully!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  - dataset/students_data.csv")
    print("  - dataset/weekly_study_logs.csv")
    print("  - dataset/dataset_summary.txt")
    print("\nYou can now use this data for ML training!")


if __name__ == '__main__':
    main()

