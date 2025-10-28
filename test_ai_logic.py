"""
StudyBuddy - AI Logic Test Suite
=================================
Unit tests for the AI study plan generation logic.

Run tests with:
    python test_ai_logic.py
    or
    pytest test_ai_logic.py
"""

import unittest
from datetime import datetime
from ai_logic import StudyPlanGenerator, generate_study_plan


class TestStudyPlanGenerator(unittest.TestCase):
    """Test cases for the StudyPlanGenerator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = StudyPlanGenerator()
    
    def test_single_subject(self):
        """Test plan generation with a single subject."""
        subjects = "Mathematics"
        hours = 6
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Should have 7 days
        self.assertEqual(len(plan), 7)
        
        # All sessions should be Mathematics
        for session in plan:
            self.assertEqual(session['subject'], 'Mathematics')
            self.assertEqual(session['duration'], 360)  # 6 hours = 360 minutes
    
    def test_two_subjects(self):
        """Test plan generation with two subjects."""
        subjects = "Math, Physics"
        hours = 6
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Should have 14 sessions (2 per day for 7 days)
        self.assertEqual(len(plan), 14)
        
        # Check that both subjects appear
        subjects_in_plan = set(session['subject'] for session in plan)
        self.assertEqual(subjects_in_plan, {'Math', 'Physics'})
    
    def test_multiple_subjects(self):
        """Test plan generation with multiple subjects."""
        subjects = "Math, Physics, Chemistry, English, History"
        hours = 8
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Should have sessions for 7 days
        days = set(session['day_name'] for session in plan)
        self.assertEqual(len(days), 7)
        
        # All subjects should appear in the plan
        subjects_in_plan = set(session['subject'] for session in plan)
        expected_subjects = {'Math', 'Physics', 'Chemistry', 'English', 'History'}
        self.assertEqual(subjects_in_plan, expected_subjects)
    
    def test_total_time_allocation(self):
        """Test that total time is approximately correct."""
        subjects = "Math, Science, English"
        hours = 6
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Calculate total time per day
        days = {}
        for session in plan:
            day = session['date']
            if day not in days:
                days[day] = 0
            days[day] += session['duration']
        
        # Each day should have approximately 360 minutes (6 hours)
        # Allow for some variation due to the algorithm
        for day, total_minutes in days.items():
            self.assertGreater(total_minutes, 300)  # At least 5 hours
            self.assertLess(total_minutes, 420)     # At most 7 hours
    
    def test_minimum_session_duration(self):
        """Test that no session is too short."""
        subjects = "Math, Physics, Chemistry, English, History, Biology"
        hours = 4
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # All sessions should be at least 30 minutes
        for session in plan:
            self.assertGreaterEqual(session['duration'], 30)
    
    def test_date_progression(self):
        """Test that dates progress correctly over 7 days."""
        subjects = "Math"
        hours = 5
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Extract unique dates
        dates = [session['date'] for session in plan]
        unique_dates = sorted(set(dates))
        
        # Should have 7 unique dates
        self.assertEqual(len(unique_dates), 7)
        
        # Dates should be consecutive
        start_date = datetime.strptime(unique_dates[0], '%Y-%m-%d')
        for i, date_str in enumerate(unique_dates):
            expected_date = start_date.replace(day=start_date.day + i)
            actual_date = datetime.strptime(date_str, '%Y-%m-%d')
            self.assertEqual(actual_date.date(), expected_date.date())
    
    def test_day_names(self):
        """Test that day names are correct."""
        subjects = "Math"
        hours = 5
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Extract unique day names
        day_names = [session['day_name'] for session in plan]
        unique_days = list(dict.fromkeys(day_names))  # Preserve order
        
        # Should have all 7 days
        self.assertEqual(len(unique_days), 7)
        
        # Should be valid day names
        valid_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        for day in unique_days:
            self.assertIn(day, valid_days)
    
    def test_invalid_subjects(self):
        """Test error handling for invalid subjects."""
        with self.assertRaises(ValueError):
            self.generator.generate_study_plan("", 6)
        
        with self.assertRaises(ValueError):
            self.generator.generate_study_plan("   ", 6)
    
    def test_invalid_hours(self):
        """Test error handling for invalid hours."""
        with self.assertRaises(ValueError):
            self.generator.generate_study_plan("Math", 0)
        
        with self.assertRaises(ValueError):
            self.generator.generate_study_plan("Math", -5)
        
        with self.assertRaises(ValueError):
            self.generator.generate_study_plan("Math", 25)
    
    def test_statistics_calculation(self):
        """Test study statistics calculation."""
        subjects = "Math, Physics, Chemistry"
        hours = 6
        
        plan = self.generator.generate_study_plan(subjects, hours)
        stats = self.generator.get_study_statistics(plan)
        
        # Check that statistics are calculated
        self.assertIn('total_minutes', stats)
        self.assertIn('total_hours', stats)
        self.assertIn('subjects_covered', stats)
        self.assertIn('average_per_day', stats)
        
        # Verify values
        self.assertGreater(stats['total_minutes'], 0)
        self.assertEqual(stats['subjects_covered'], 3)
        self.assertAlmostEqual(stats['total_hours'], stats['total_minutes'] / 60, places=2)
    
    def test_convenience_function(self):
        """Test the convenience function."""
        subjects = "Math, Science"
        hours = 5
        
        plan = generate_study_plan(subjects, hours)
        
        # Should return a valid plan
        self.assertIsInstance(plan, list)
        self.assertGreater(len(plan), 0)
        
        # Each session should have required fields
        for session in plan:
            self.assertIn('date', session)
            self.assertIn('day_name', session)
            self.assertIn('subject', session)
            self.assertIn('duration', session)
    
    def test_subject_rotation(self):
        """Test that subjects are rotated across days."""
        subjects = "Math, Physics, Chemistry"
        hours = 6
        
        plan = self.generator.generate_study_plan(subjects, hours)
        
        # Group sessions by day
        days = {}
        for session in plan:
            day = session['day_name']
            if day not in days:
                days[day] = []
            days[day].append(session['subject'])
        
        # Each day should have variety (not all same subject)
        for day, day_subjects in days.items():
            if len(day_subjects) > 1:
                # If multiple sessions, should have different subjects
                self.assertGreater(len(set(day_subjects)), 1)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = StudyPlanGenerator()
    
    def test_minimum_hours(self):
        """Test with minimum hours (1 hour)."""
        plan = self.generator.generate_study_plan("Math", 1)
        self.assertEqual(len(plan), 7)
        for session in plan:
            self.assertEqual(session['duration'], 60)
    
    def test_maximum_hours(self):
        """Test with maximum hours (24 hours)."""
        plan = self.generator.generate_study_plan("Math", 24)
        self.assertEqual(len(plan), 7)
        for session in plan:
            self.assertEqual(session['duration'], 1440)  # 24 * 60
    
    def test_decimal_hours(self):
        """Test with decimal hours."""
        plan = self.generator.generate_study_plan("Math", 6.5)
        
        # Total should be approximately 6.5 hours per day
        days = {}
        for session in plan:
            day = session['date']
            if day not in days:
                days[day] = 0
            days[day] += session['duration']
        
        for total_minutes in days.values():
            self.assertAlmostEqual(total_minutes, 390, delta=30)  # 6.5 hours ± 30 min
    
    def test_many_subjects(self):
        """Test with many subjects."""
        subjects = ", ".join([f"Subject{i}" for i in range(1, 11)])  # 10 subjects
        plan = self.generator.generate_study_plan(subjects, 8)
        
        # Should handle many subjects gracefully
        self.assertGreater(len(plan), 0)
        subjects_in_plan = set(session['subject'] for session in plan)
        self.assertEqual(len(subjects_in_plan), 10)


def run_tests():
    """Run all tests and display results."""
    print("=" * 60)
    print("StudyBuddy - AI Logic Test Suite")
    print("=" * 60)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestStudyPlanGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)

