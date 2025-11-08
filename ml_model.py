"""
Machine Learning Model for StudyBuddy
Predicts optimal study hours and performance based on student data
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report
import joblib
import os


class StudyBuddyMLModel:
    """Machine Learning model for study predictions"""
    
    def __init__(self):
        """Initialize ML models"""
        self.hours_predictor = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.performance_classifier = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        
    def preprocess_data(self, df):
        """Preprocess the dataset"""
        # Create a copy
        data = df.copy()
        
        # Encode categorical variables
        categorical_cols = ['grade_level', 'study_pattern', 'goal', 'environment']
        
        for col in categorical_cols:
            if col in data.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    data[col + '_encoded'] = self.label_encoders[col].fit_transform(data[col])
                else:
                    data[col + '_encoded'] = self.label_encoders[col].transform(data[col])
        
        # Convert boolean to int
        if 'uses_digital_tools' in data.columns:
            data['uses_digital_tools'] = data['uses_digital_tools'].astype(int)
        
        return data
    
    def prepare_features(self, data, target_col=None):
        """Prepare feature matrix"""
        # Feature columns
        feature_cols = [
            'age', 'num_subjects', 'grade_level_encoded', 
            'study_pattern_encoded', 'goal_encoded',
            'session_duration', 'break_frequency', 'distraction_level',
            'environment_encoded', 'uses_digital_tools'
        ]
        
        # Filter available columns
        available_cols = [col for col in feature_cols if col in data.columns]
        
        X = data[available_cols]
        
        if target_col and target_col in data.columns:
            y = data[target_col]
            return X, y
        
        return X
    
    def train_hours_predictor(self, df):
        """Train model to predict optimal study hours"""
        print("Training hours predictor...")

        # Preprocess
        data = self.preprocess_data(df)

        # Prepare features and target
        X, y = self.prepare_features(data, 'hours_per_day')

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Train model
        self.hours_predictor.fit(X_train_scaled, y_train)

        # Evaluate
        y_pred = self.hours_predictor.predict(X_test_scaled)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        print(f"Hours Predictor - MSE: {mse:.4f}, R²: {r2:.4f}")

        # Create training and validation cost graphs
        self.create_cost_graphs(X_train_scaled, y_train, X_test_scaled, y_test)

        return mse, r2
    
    def train_performance_classifier(self, df):
        """Train model to classify performance level"""
        print("Training performance classifier...")
        
        # Preprocess
        data = self.preprocess_data(df)
        
        # Encode performance levels
        if 'performance_level_encoded' not in self.label_encoders:
            self.label_encoders['performance_level'] = LabelEncoder()
            data['performance_level_encoded'] = self.label_encoders['performance_level'].fit_transform(
                data['performance_level']
            )
        
        # Prepare features and target
        X = self.prepare_features(data)
        
        # Add hours_per_day as a feature for performance prediction
        if 'hours_per_day' in data.columns:
            X = pd.concat([X, data[['hours_per_day']]], axis=1)
        
        y = data['performance_level_encoded']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train model
        self.performance_classifier.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.performance_classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Performance Classifier - Accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(
            y_test, y_pred,
            target_names=self.label_encoders['performance_level'].classes_
        ))
        
        return accuracy
    
    def train(self, dataset_path='dataset/students_data.csv'):
        """Train all models"""
        print("=" * 60)
        print("Training StudyBuddy ML Models")
        print("=" * 60)
        
        # Load dataset
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset not found: {dataset_path}")
        
        df = pd.read_csv(dataset_path)
        print(f"\nLoaded dataset: {len(df)} students")
        
        # Train models
        hours_metrics = self.train_hours_predictor(df)
        perf_metrics = self.train_performance_classifier(df)
        
        self.is_trained = True
        
        print("\n" + "=" * 60)
        print("Training Complete!")
        print("=" * 60)
        
        return hours_metrics, perf_metrics
    
    def predict_study_hours(self, student_data):
        """Predict optimal study hours for a student"""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Convert to DataFrame
        if isinstance(student_data, dict):
            student_data = pd.DataFrame([student_data])
        
        # Preprocess
        data = self.preprocess_data(student_data)
        X = self.prepare_features(data)
        
        # Scale
        X_scaled = self.scaler.transform(X)
        
        # Predict
        hours = self.hours_predictor.predict(X_scaled)[0]
        
        return round(hours, 1)
    
    def predict_performance(self, student_data):
        """Predict performance level for a student"""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Convert to DataFrame
        if isinstance(student_data, dict):
            student_data = pd.DataFrame([student_data])
        
        # Preprocess
        data = self.preprocess_data(student_data)
        X = self.prepare_features(data)
        
        # Add hours if available
        if 'hours_per_day' in data.columns:
            X = pd.concat([X, data[['hours_per_day']]], axis=1)
        
        # Predict
        perf_encoded = self.performance_classifier.predict(X)[0]
        performance = self.label_encoders['performance_level'].inverse_transform([perf_encoded])[0]
        
        # Get probability
        probabilities = self.performance_classifier.predict_proba(X)[0]
        confidence = max(probabilities) * 100
        
        return performance, confidence
    
    def save_models(self, model_dir='models'):
        """Save trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        joblib.dump(self.hours_predictor, os.path.join(model_dir, 'hours_predictor.pkl'))
        joblib.dump(self.performance_classifier, os.path.join(model_dir, 'performance_classifier.pkl'))
        joblib.dump(self.scaler, os.path.join(model_dir, 'scaler.pkl'))
        joblib.dump(self.label_encoders, os.path.join(model_dir, 'label_encoders.pkl'))
        
        print(f"\nModels saved to {model_dir}/")
    
    def load_models(self, model_dir='models'):
        """Load trained models"""
        self.hours_predictor = joblib.load(os.path.join(model_dir, 'hours_predictor.pkl'))
        self.performance_classifier = joblib.load(os.path.join(model_dir, 'performance_classifier.pkl'))
        self.scaler = joblib.load(os.path.join(model_dir, 'scaler.pkl'))
        self.label_encoders = joblib.load(os.path.join(model_dir, 'label_encoders.pkl'))
        
        self.is_trained = True
        print(f"Models loaded from {model_dir}/")
    
    def create_cost_graphs(self, X_train, y_train, X_test, y_test):
        """Create training and validation cost graphs"""
        import matplotlib.pyplot as plt

        # Calculate training and validation errors for different numbers of estimators
        train_errors = []
        val_errors = []
        n_estimators_range = range(10, 101, 10)

        for n_est in n_estimators_range:
            # Train with different number of estimators
            temp_model = RandomForestRegressor(
                n_estimators=n_est,
                max_depth=10,
                random_state=42
            )
            temp_model.fit(X_train, y_train)

            # Training error
            train_pred = temp_model.predict(X_train)
            train_mse = mean_squared_error(y_train, train_pred)
            train_errors.append(train_mse)

            # Validation error
            val_pred = temp_model.predict(X_test)
            val_mse = mean_squared_error(y_test, val_pred)
            val_errors.append(val_mse)

        # Create the plot
        plt.figure(figsize=(12, 6))

        plt.subplot(1, 2, 1)
        plt.plot(n_estimators_range, train_errors, 'b-', label='Training Error', linewidth=2)
        plt.plot(n_estimators_range, val_errors, 'r-', label='Validation Error', linewidth=2)
        plt.xlabel('Number of Estimators')
        plt.ylabel('Mean Squared Error')
        plt.title('Training vs Validation Error')
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.subplot(1, 2, 2)
        plt.plot(n_estimators_range, train_errors, 'b-', label='Training Error', linewidth=2)
        plt.plot(n_estimators_range, val_errors, 'r-', label='Validation Error', linewidth=2)
        plt.xlabel('Number of Estimators')
        plt.ylabel('Mean Squared Error (Log Scale)')
        plt.title('Training vs Validation Error (Log Scale)')
        plt.legend()
        plt.yscale('log')
        plt.grid(True, alpha=0.3)

        plt.tight_layout()

        # Save the plot
        os.makedirs('static/visualizations', exist_ok=True)
        plt.savefig('static/visualizations/training_validation_cost.png', dpi=300, bbox_inches='tight')
        plt.close()

        print("✓ Created: training_validation_cost.png")

    def get_feature_importance(self):
        """Get feature importance from the hours predictor"""
        if not self.is_trained:
            raise ValueError("Model not trained.")

        feature_names = [
            'age', 'num_subjects', 'grade_level',
            'study_pattern', 'goal',
            'session_duration', 'break_frequency', 'distraction_level',
            'environment', 'uses_digital_tools'
        ]

        importances = self.hours_predictor.feature_importances_

        feature_importance = sorted(
            zip(feature_names, importances),
            key=lambda x: x[1],
            reverse=True
        )

        return feature_importance


def main():
    """Main function to train and save models"""
    # Initialize model
    model = StudyBuddyMLModel()
    
    # Train
    model.train('dataset/students_data.csv')
    
    # Save models
    model.save_models()
    
    # Show feature importance
    print("\nFeature Importance:")
    for feature, importance in model.get_feature_importance():
        print(f"  {feature}: {importance:.4f}")
    
    # Test prediction
    print("\n" + "=" * 60)
    print("Testing Predictions")
    print("=" * 60)
    
    test_student = {
        'age': 17,
        'num_subjects': 5,
        'grade_level': '12th',
        'study_pattern': 'Evening',
        'goal': 'University entrance',
        'session_duration': 60,
        'break_frequency': 30,
        'distraction_level': 4,
        'environment': 'Library',
        'uses_digital_tools': True
    }
    
    predicted_hours = model.predict_study_hours(test_student)
    test_student['hours_per_day'] = predicted_hours
    performance, confidence = model.predict_performance(test_student)
    
    print(f"\nTest Student Profile:")
    print(f"  Age: {test_student['age']}")
    print(f"  Grade: {test_student['grade_level']}")
    print(f"  Subjects: {test_student['num_subjects']}")
    print(f"  Goal: {test_student['goal']}")
    print(f"\nPredictions:")
    print(f"  Recommended Study Hours: {predicted_hours} hours/day")
    print(f"  Expected Performance: {performance} ({confidence:.1f}% confidence)")


if __name__ == '__main__':
    main()

