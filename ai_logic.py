"""
StudyBuddy - AI Logic Module
=============================
This module contains the AI-based logic for generating personalized study plans.
It uses a rule-based algorithm to distribute study time across subjects and days.

Author: StudyBuddy Team
Date: 2025-10-28
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict


class StudyPlanGenerator:
    """
    AI-powered study plan generator that creates optimized weekly schedules.
    
    This class implements a rule-based algorithm that:
    1. Distributes subjects evenly across 7 days
    2. Allocates study time based on available hours per day
    3. Ensures balanced coverage of all subjects
    4. Adds variety to prevent monotony
    """
    
    def __init__(self):
        """Initialize the study plan generator."""
        self.days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    def generate_study_plan(self, subjects: str, hours_per_day: float) -> List[Dict]:
        """
        Generate a 7-day personalized study plan.
        
        Args:
            subjects (str): Comma-separated list of subjects to study
            hours_per_day (float): Number of hours available for study each day
        
        Returns:
            List[Dict]: A list of study sessions, each containing:
                - date: The date of the study session
                - day_name: Name of the day (Monday, Tuesday, etc.)
                - subject: Subject to study
                - duration: Duration in minutes
        
        Example:
            >>> generator = StudyPlanGenerator()
            >>> plan = generator.generate_study_plan("Math, Physics, Chemistry", 6)
            >>> print(plan[0])
            {'date': '2025-10-28', 'day_name': 'Monday', 'subject': 'Math', 'duration': 120}
        """
        # Parse and clean subjects
        subject_list = [s.strip() for s in subjects.split(',') if s.strip()]
        
        if not subject_list:
            raise ValueError("At least one subject must be provided")
        
        if hours_per_day <= 0 or hours_per_day > 24:
            raise ValueError("Hours per day must be between 0 and 24")
        
        # Convert hours to minutes
        total_minutes_per_day = int(hours_per_day * 60)
        
        # Generate the study plan
        study_plan = []
        start_date = datetime.now()
        
        for day_index in range(7):
            current_date = start_date + timedelta(days=day_index)
            day_name = self.days_of_week[day_index]
            
            # Generate study sessions for this day
            daily_sessions = self._generate_daily_sessions(
                subject_list, 
                total_minutes_per_day, 
                current_date, 
                day_name,
                day_index
            )
            
            study_plan.extend(daily_sessions)
        
        return study_plan
    
    def _generate_daily_sessions(
        self, 
        subjects: List[str], 
        total_minutes: int, 
        date: datetime, 
        day_name: str,
        day_index: int
    ) -> List[Dict]:
        """
        Generate study sessions for a single day.
        
        This method implements the core AI logic:
        - Distributes time among subjects
        - Ensures variety by rotating subjects
        - Adjusts session lengths based on subject complexity
        
        Args:
            subjects: List of subjects to study
            total_minutes: Total study time available for the day
            date: Date of the study session
            day_name: Name of the day
            day_index: Index of the day (0-6)
        
        Returns:
            List of study sessions for the day
        """
        sessions = []
        num_subjects = len(subjects)
        
        # Strategy 1: For days with fewer subjects, focus on depth
        # Strategy 2: For days with more subjects, focus on breadth
        
        if num_subjects == 1:
            # Single subject - one long session
            sessions.append({
                'date': date.strftime('%Y-%m-%d'),
                'day_name': day_name,
                'subject': subjects[0],
                'duration': total_minutes
            })
        elif num_subjects == 2:
            # Two subjects - split time with slight variation
            split_ratio = random.choice([0.5, 0.6, 0.4])  # Add variety
            time1 = int(total_minutes * split_ratio)
            time2 = total_minutes - time1
            
            # Alternate which subject gets more time
            if day_index % 2 == 0:
                sessions.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_name,
                    'subject': subjects[0],
                    'duration': time1
                })
                sessions.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_name,
                    'subject': subjects[1],
                    'duration': time2
                })
            else:
                sessions.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_name,
                    'subject': subjects[1],
                    'duration': time1
                })
                sessions.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day_name': day_name,
                    'subject': subjects[0],
                    'duration': time2
                })
        else:
            # Multiple subjects - use intelligent distribution
            sessions = self._distribute_multiple_subjects(
                subjects, 
                total_minutes, 
                date, 
                day_name, 
                day_index
            )
        
        return sessions
    
    def _distribute_multiple_subjects(
        self, 
        subjects: List[str], 
        total_minutes: int, 
        date: datetime, 
        day_name: str,
        day_index: int
    ) -> List[Dict]:
        """
        Distribute study time among multiple subjects using AI logic.
        
        Algorithm:
        1. Rotate subjects across days to ensure all are covered
        2. Allocate time based on priority (can be enhanced with ML)
        3. Add randomness to prevent monotony
        
        Args:
            subjects: List of subjects
            total_minutes: Total available time
            date: Current date
            day_name: Name of the day
            day_index: Day index (0-6)
        
        Returns:
            List of study sessions
        """
        sessions = []
        num_subjects = len(subjects)
        
        # Determine how many subjects to study today (2-3 subjects per day for variety)
        subjects_today = min(3, num_subjects)
        
        # Rotate subjects based on day to ensure all subjects are covered
        start_index = (day_index * 2) % num_subjects
        selected_subjects = []
        
        for i in range(subjects_today):
            subject_index = (start_index + i) % num_subjects
            selected_subjects.append(subjects[subject_index])
        
        # Remove duplicates while preserving order
        selected_subjects = list(dict.fromkeys(selected_subjects))
        
        # Distribute time among selected subjects
        base_time = total_minutes // len(selected_subjects)
        remaining_time = total_minutes % len(selected_subjects)
        
        for i, subject in enumerate(selected_subjects):
            # Add remaining time to the first subject
            duration = base_time + (remaining_time if i == 0 else 0)
            
            # Add slight variation (±10%) for more natural scheduling
            variation = random.randint(-10, 10)
            duration = max(30, duration + variation)  # Minimum 30 minutes per session
            
            sessions.append({
                'date': date.strftime('%Y-%m-%d'),
                'day_name': day_name,
                'subject': subject,
                'duration': duration
            })
        
        return sessions
    
    def get_study_statistics(self, study_plan: List[Dict]) -> Dict:
        """
        Calculate statistics for the generated study plan.
        
        Args:
            study_plan: The generated study plan
        
        Returns:
            Dictionary containing statistics:
                - total_minutes: Total study time in minutes
                - total_hours: Total study time in hours
                - subjects_covered: Number of unique subjects
                - average_per_day: Average study time per day
        """
        total_minutes = sum(session['duration'] for session in study_plan)
        unique_subjects = set(session['subject'] for session in study_plan)
        
        return {
            'total_minutes': total_minutes,
            'total_hours': round(total_minutes / 60, 2),
            'subjects_covered': len(unique_subjects),
            'average_per_day': round(total_minutes / 7, 2)
        }


# Convenience function for easy import
def generate_study_plan(subjects: str, hours_per_day: float) -> List[Dict]:
    """
    Convenience function to generate a study plan.
    
    Args:
        subjects: Comma-separated list of subjects
        hours_per_day: Hours available per day
    
    Returns:
        Generated study plan
    """
    generator = StudyPlanGenerator()
    return generator.generate_study_plan(subjects, hours_per_day)


# Example usage and testing
if __name__ == "__main__":
    # Test the study plan generator
    print("=" * 60)
    print("StudyBuddy AI - Study Plan Generator Test")
    print("=" * 60)
    
    test_subjects = "Mathematics, Physics, Chemistry, English, History"
    test_hours = 6
    
    print(f"\nGenerating study plan for:")
    print(f"Subjects: {test_subjects}")
    print(f"Hours per day: {test_hours}")
    print("\n" + "-" * 60)
    
    generator = StudyPlanGenerator()
    plan = generator.generate_study_plan(test_subjects, test_hours)
    
    print(f"\n{'Day':<12} {'Date':<12} {'Subject':<15} {'Duration':<10}")
    print("-" * 60)
    
    for session in plan:
        print(f"{session['day_name']:<12} {session['date']:<12} {session['subject']:<15} {session['duration']} min")
    
    stats = generator.get_study_statistics(plan)
    print("\n" + "=" * 60)
    print("Statistics:")
    print(f"Total study time: {stats['total_hours']} hours ({stats['total_minutes']} minutes)")
    print(f"Subjects covered: {stats['subjects_covered']}")
    print(f"Average per day: {stats['average_per_day']} minutes")
    print("=" * 60)

