"""
Training Script for StudyBuddy ML Models
Generates dataset, trains models, and creates visualizations
"""

import os
import sys
from dataset.generate_dataset import StudyDatasetGenerator
from ml_model import StudyBuddyMLModel
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


def generate_dataset():
    """Generate training dataset"""
    print("=" * 70)
    print("STEP 1: Generating Dataset")
    print("=" * 70)
    
    generator = StudyDatasetGenerator(num_students=1000)
    generator.generate_complete_dataset()
    generator.save_to_csv()
    
    print("\n✅ Dataset generated successfully!\n")


def train_models():
    """Train ML models"""
    print("=" * 70)
    print("STEP 2: Training Machine Learning Models")
    print("=" * 70)
    
    model = StudyBuddyMLModel()
    model.train('dataset/students_data.csv')
    model.save_models()
    
    print("\n✅ Models trained and saved successfully!\n")
    
    return model


def create_visualizations(model):
    """Create data visualizations"""
    print("=" * 70)
    print("STEP 3: Creating Visualizations")
    print("=" * 70)
    
    # Load dataset
    df = pd.read_csv('dataset/students_data.csv')
    
    # Create visualizations directory
    os.makedirs('static/visualizations', exist_ok=True)
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 8)
    
    # 1. Study Hours Distribution
    plt.figure(figsize=(10, 6))
    plt.hist(df['hours_per_day'], bins=30, color='#667eea', edgecolor='black', alpha=0.7)
    plt.xlabel('Study Hours per Day', fontsize=12)
    plt.ylabel('Number of Students', fontsize=12)
    plt.title('Distribution of Study Hours', fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.savefig('static/visualizations/hours_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: hours_distribution.png")
    
    # 2. Performance vs Study Hours
    plt.figure(figsize=(10, 6))
    performance_order = ['Poor', 'Below Average', 'Average', 'Good', 'Excellent']
    sns.boxplot(data=df, x='performance_level', y='hours_per_day', 
                order=performance_order, palette='viridis')
    plt.xlabel('Performance Level', fontsize=12)
    plt.ylabel('Study Hours per Day', fontsize=12)
    plt.title('Study Hours vs Performance Level', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45)
    plt.savefig('static/visualizations/performance_vs_hours.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: performance_vs_hours.png")
    
    # 3. Average Score by Grade Level
    plt.figure(figsize=(10, 6))
    grade_avg = df.groupby('grade_level')['avg_score'].mean().sort_values()
    grade_avg.plot(kind='barh', color='#764ba2')
    plt.xlabel('Average Score (%)', fontsize=12)
    plt.ylabel('Grade Level', fontsize=12)
    plt.title('Average Scores by Grade Level', fontsize=14, fontweight='bold')
    plt.grid(axis='x', alpha=0.3)
    plt.savefig('static/visualizations/scores_by_grade.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: scores_by_grade.png")
    
    # 4. Study Pattern Distribution
    plt.figure(figsize=(10, 6))
    pattern_counts = df['study_pattern'].value_counts()
    colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
    plt.pie(pattern_counts.values, labels=pattern_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90)
    plt.title('Study Pattern Distribution', fontsize=14, fontweight='bold')
    plt.savefig('static/visualizations/study_patterns.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: study_patterns.png")
    
    # 5. Correlation Heatmap
    plt.figure(figsize=(12, 8))
    numeric_cols = ['age', 'num_subjects', 'hours_per_day', 'avg_score', 
                    'consistency_score', 'completion_rate', 'session_duration',
                    'break_frequency', 'distraction_level', 'retention_rate']
    correlation = df[numeric_cols].corr()
    sns.heatmap(correlation, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, linewidths=1)
    plt.title('Feature Correlation Heatmap', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('static/visualizations/correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: correlation_heatmap.png")
    
    # 6. Feature Importance
    plt.figure(figsize=(10, 6))
    feature_importance = model.get_feature_importance()
    features = [f[0] for f in feature_importance]
    importances = [f[1] for f in feature_importance]
    
    plt.barh(features, importances, color='#667eea')
    plt.xlabel('Importance', fontsize=12)
    plt.ylabel('Features', fontsize=12)
    plt.title('Feature Importance for Study Hours Prediction', fontsize=14, fontweight='bold')
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig('static/visualizations/feature_importance.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: feature_importance.png")
    
    # 7. Consistency vs Completion Rate
    plt.figure(figsize=(10, 6))
    plt.scatter(df['consistency_score'], df['completion_rate'], 
                c=df['avg_score'], cmap='viridis', alpha=0.6, s=50)
    plt.colorbar(label='Average Score (%)')
    plt.xlabel('Consistency Score', fontsize=12)
    plt.ylabel('Completion Rate (%)', fontsize=12)
    plt.title('Consistency vs Completion Rate (colored by Score)', fontsize=14, fontweight='bold')
    plt.grid(alpha=0.3)
    plt.savefig('static/visualizations/consistency_vs_completion.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: consistency_vs_completion.png")
    
    # 8. Subject Count Distribution
    plt.figure(figsize=(10, 6))
    subject_counts = df['num_subjects'].value_counts().sort_index()
    plt.bar(subject_counts.index, subject_counts.values, color='#764ba2', edgecolor='black')
    plt.xlabel('Number of Subjects', fontsize=12)
    plt.ylabel('Number of Students', fontsize=12)
    plt.title('Distribution of Subject Count', fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.savefig('static/visualizations/subject_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ Created: subject_distribution.png")
    
    print("\n✅ All visualizations created successfully!\n")


def create_summary_report():
    """Create a summary report"""
    print("=" * 70)
    print("STEP 4: Creating Summary Report")
    print("=" * 70)
    
    df = pd.read_csv('dataset/students_data.csv')
    
    report = []
    report.append("=" * 70)
    report.append("STUDYBUDDY ML MODEL - TRAINING SUMMARY REPORT")
    report.append("=" * 70)
    report.append("")
    report.append(f"Training Date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    report.append("DATASET STATISTICS")
    report.append("-" * 70)
    report.append(f"Total Students: {len(df)}")
    report.append(f"Average Study Hours/Day: {df['hours_per_day'].mean():.2f}")
    report.append(f"Average Score: {df['avg_score'].mean():.2f}%")
    report.append(f"Average Consistency: {df['consistency_score'].mean():.2f}%")
    report.append(f"Average Completion Rate: {df['completion_rate'].mean():.2f}%")
    report.append("")
    report.append("PERFORMANCE DISTRIBUTION")
    report.append("-" * 70)
    perf_dist = df['performance_level'].value_counts()
    for perf, count in perf_dist.items():
        percentage = (count / len(df)) * 100
        report.append(f"{perf}: {count} students ({percentage:.1f}%)")
    report.append("")
    report.append("STUDY PATTERNS")
    report.append("-" * 70)
    pattern_dist = df['study_pattern'].value_counts()
    for pattern, count in pattern_dist.items():
        percentage = (count / len(df)) * 100
        report.append(f"{pattern}: {count} students ({percentage:.1f}%)")
    report.append("")
    report.append("KEY INSIGHTS")
    report.append("-" * 70)
    
    # Calculate insights
    high_performers = df[df['performance_level'].isin(['Excellent', 'Good'])]
    low_performers = df[df['performance_level'].isin(['Poor', 'Below Average'])]
    
    report.append(f"High performers study average: {high_performers['hours_per_day'].mean():.2f} hrs/day")
    report.append(f"Low performers study average: {low_performers['hours_per_day'].mean():.2f} hrs/day")
    report.append(f"Optimal study hours range: {df[df['avg_score'] >= 80]['hours_per_day'].mean():.2f} hrs/day")
    report.append("")
    report.append("=" * 70)
    report.append("MODELS TRAINED SUCCESSFULLY")
    report.append("=" * 70)
    report.append("✓ Study Hours Predictor (Random Forest)")
    report.append("✓ Performance Classifier (Gradient Boosting)")
    report.append("")
    report.append("Models saved in: models/")
    report.append("Visualizations saved in: static/visualizations/")
    report.append("")
    report.append("=" * 70)
    
    # Save report
    with open('TRAINING_REPORT.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    # Print report
    print('\n'.join(report))
    
    print("\n✅ Training report saved to TRAINING_REPORT.txt\n")


def main():
    """Main training pipeline"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "STUDYBUDDY ML TRAINING PIPELINE" + " " * 21 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    try:
        # Step 1: Generate dataset
        generate_dataset()
        
        # Step 2: Train models
        model = train_models()
        
        # Step 3: Create visualizations
        create_visualizations(model)
        
        # Step 4: Create summary report
        create_summary_report()
        
        print("\n")
        print("╔" + "=" * 68 + "╗")
        print("║" + " " * 20 + "TRAINING COMPLETED!" + " " * 28 + "║")
        print("╚" + "=" * 68 + "╝")
        print("\n")
        print("Next Steps:")
        print("  1. Review visualizations in: static/visualizations/")
        print("  2. Check training report: TRAINING_REPORT.txt")
        print("  3. Run the Flask app: python app.py")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during training: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

