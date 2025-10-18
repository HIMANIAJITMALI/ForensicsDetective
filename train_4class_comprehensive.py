#!/usr/bin/env python3
"""
Task 5.5: Comprehensive 4-Class PDF Provenance Analysis
========================================================
Complete experimental pipeline with:
- 4-class classification (Word, Google Docs, Python/ReportLab, HTML2PDF)
- K-fold cross-validation
- Statistical significance testing
- Comprehensive performance metrics
- Error analysis and computational performance measurement
"""

import numpy as np
import pickle
import time
from pathlib import Path
from PIL import Image
from sklearn.svm import SVC
from sklearn.linear_model import SGDClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import (accuracy_score, precision_recall_fscore_support,
                              confusion_matrix, classification_report)
import xgboost as xgb
from scipy import stats
import warnings
warnings.filterwarnings('ignore')


def load_4class_dataset(word_dir="word_pdfs_png",
                        google_dir="google_docs_pdfs_png",
                        python_dir="python_pdfs_png",
                        html_dir="html2pdf_pdfs_png",
                        samples_per_class=100):
    """
    Load balanced dataset from all 4 PDF generation sources

    Classes:
    0 = Word/LibreOffice
    1 = Google Docs
    2 = Python/ReportLab
    3 = HTML2PDF
    """
    print("\n" + "="*70)
    print("PDF Provenance Detection - 4-Class Comprehensive Analysis")
    print("="*70)
    print("Classes: Word (0), Google Docs (1), Python (2), HTML2PDF (3)")
    print("="*70)

    X = []
    y = []
    class_names = ["Word", "Google", "Python", "HTML2PDF"]

    print(f"\nLoading {samples_per_class} samples per class...")

    # Load Word PDFs
    word_path = Path(word_dir)
    word_files = sorted(list(word_path.glob("*.png")))[:samples_per_class]
    print(f"Loading {len(word_files)} Word-generated images...")
    for i, img_file in enumerate(word_files):
        if (i + 1) % 50 == 0:
            print(f"  Loaded {i+1}/{len(word_files)} Word images")
        img = Image.open(img_file).convert('L').resize((200, 200))
        img_array = np.array(img).flatten()
        X.append(img_array)
        y.append(0)
    print(f"  Loaded {len(word_files)}/{len(word_files)} Word images")

    # Load Google Docs PDFs
    google_path = Path(google_dir)
    google_files = sorted(list(google_path.glob("*.png")))[:samples_per_class]
    print(f"Loading {len(google_files)} Google Docs-generated images...")
    for i, img_file in enumerate(google_files):
        if (i + 1) % 50 == 0:
            print(f"  Loaded {i+1}/{len(google_files)} Google images")
        img = Image.open(img_file).convert('L').resize((200, 200))
        img_array = np.array(img).flatten()
        X.append(img_array)
        y.append(1)
    print(f"  Loaded {len(google_files)}/{len(google_files)} Google images")

    # Load Python/ReportLab PDFs
    python_path = Path(python_dir)
    python_files = sorted(list(python_path.glob("*.png")))[:samples_per_class]
    print(f"Loading {len(python_files)} Python-generated images...")
    for i, img_file in enumerate(python_files):
        if (i + 1) % 50 == 0:
            print(f"  Loaded {i+1}/{len(python_files)} Python images")
        img = Image.open(img_file).convert('L').resize((200, 200))
        img_array = np.array(img).flatten()
        X.append(img_array)
        y.append(2)
    print(f"  Loaded {len(python_files)}/{len(python_files)} Python images")

    # Load HTML2PDF PDFs
    html_path = Path(html_dir)
    html_files = sorted(list(html_path.glob("*.png")))[:samples_per_class]
    print(f"Loading {len(html_files)} HTML2PDF-generated images...")
    for i, img_file in enumerate(html_files):
        if (i + 1) % 50 == 0:
            print(f"  Loaded {i+1}/{len(html_files)} HTML images")
        img = Image.open(img_file).convert('L').resize((200, 200))
        img_array = np.array(img).flatten()
        X.append(img_array)
        y.append(3)
    print(f"  Loaded {len(html_files)}/{len(html_files)} HTML images")

    X = np.array(X)
    y = np.array(y)

    print(f"\nDataset loaded: {len(X)} samples, {X.shape[1]} features per sample")
    print(f"Class distribution: Word={np.sum(y==0)}, Google={np.sum(y==1)}, "
          f"Python={np.sum(y==2)}, HTML={np.sum(y==3)}")

    # Class separability analysis
    print("\n=== Class Separability Analysis ===")
    for class_idx, class_name in enumerate(class_names):
        class_data = X[y == class_idx]
        mean_intensity = np.mean(class_data)
        std_intensity = np.std(class_data)
        print(f"{class_name:8s}: {len(class_data)} samples, "
              f"mean intensity: {mean_intensity:.2f}, std: {std_intensity:.2f}")

    return X, y, class_names


def train_with_cv_metrics(clf, clf_name, X, y, n_folds=5):
    """
    Train classifier with k-fold cross-validation and collect comprehensive metrics
    """
    print(f"\n{'='*70}")
    print(f"Training {clf_name} with {n_folds}-Fold Cross-Validation")
    print(f"{'='*70}")

    # Stratified k-fold cross-validation
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)

    # Metrics to track
    cv_scores = []
    train_times = []
    predict_times = []
    all_y_true = []
    all_y_pred = []

    fold_num = 1
    for train_idx, test_idx in skf.split(X, y):
        print(f"\nFold {fold_num}/{n_folds}...")

        # Split data
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        # Normalize
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # Train
        start_time = time.time()
        clf.fit(X_train_scaled, y_train)
        train_time = time.time() - start_time
        train_times.append(train_time)

        # Predict
        start_time = time.time()
        y_pred = clf.predict(X_test_scaled)
        predict_time = time.time() - start_time
        predict_times.append(predict_time)

        # Metrics
        acc = accuracy_score(y_test, y_pred)
        cv_scores.append(acc)

        # Store for global confusion matrix
        all_y_true.extend(y_test)
        all_y_pred.extend(y_pred)

        print(f"  Accuracy: {acc:.4f}")
        print(f"  Train time: {train_time:.2f}s")
        print(f"  Predict time: {predict_time:.4f}s")

        fold_num += 1

    # Aggregate results
    results = {
        'clf_name': clf_name,
        'cv_scores': cv_scores,
        'mean_accuracy': np.mean(cv_scores),
        'std_accuracy': np.std(cv_scores),
        'mean_train_time': np.mean(train_times),
        'std_train_time': np.std(train_times),
        'mean_predict_time': np.mean(predict_times),
        'std_predict_time': np.std(predict_times),
        'total_train_time': np.sum(train_times),
        'y_true': np.array(all_y_true),
        'y_pred': np.array(all_y_pred)
    }

    print(f"\n{clf_name} Cross-Validation Results:")
    print(f"  Mean Accuracy: {results['mean_accuracy']:.4f} (+/- {results['std_accuracy']:.4f})")
    print(f"  Mean Train Time: {results['mean_train_time']:.2f}s (+/- {results['std_train_time']:.2f}s)")
    print(f"  Mean Predict Time: {results['mean_predict_time']:.4f}s (+/- {results['std_predict_time']:.4f}s)")

    return results


def print_confusion_matrix(y_true, y_pred, class_names, clf_name):
    """
    Print formatted confusion matrix with row/column labels
    """
    cm = confusion_matrix(y_true, y_pred)

    print(f"\n{clf_name} Confusion Matrix:")
    print("="*60)

    # Header
    print(f"{'':12s}", end="")
    for name in class_names:
        print(f"{name:>10s}", end="")
    print()

    # Rows
    for i, name in enumerate(class_names):
        print(f"{name:12s}", end="")
        for j in range(len(class_names)):
            print(f"{cm[i,j]:>10d}", end="")
        print()

    return cm


def statistical_significance_tests(results_dict):
    """
    Perform statistical significance tests between classifiers
    """
    print(f"\n{'='*70}")
    print("Statistical Significance Testing")
    print(f"{'='*70}")

    classifiers = list(results_dict.keys())
    n_classifiers = len(classifiers)

    # Pairwise t-tests
    print("\nPairwise T-Tests (p-values):")
    print("-" * 60)

    for i in range(n_classifiers):
        for j in range(i+1, n_classifiers):
            clf1_name = classifiers[i]
            clf2_name = classifiers[j]

            scores1 = results_dict[clf1_name]['cv_scores']
            scores2 = results_dict[clf2_name]['cv_scores']

            # Paired t-test
            t_stat, p_value = stats.ttest_rel(scores1, scores2)

            sig_marker = "***" if p_value < 0.001 else "**" if p_value < 0.01 else "*" if p_value < 0.05 else ""

            print(f"{clf1_name:15s} vs {clf2_name:15s}: "
                  f"p={p_value:.4f} {sig_marker}")

    print("\n* p<0.05, ** p<0.01, *** p<0.001")

    # ANOVA F-test
    all_scores = [results_dict[clf]['cv_scores'] for clf in classifiers]
    f_stat, p_value = stats.f_oneway(*all_scores)

    print(f"\nOne-Way ANOVA:")
    print(f"  F-statistic: {f_stat:.4f}")
    print(f"  p-value: {p_value:.6f}")

    if p_value < 0.05:
        print("  Result: Significant difference between classifiers (p<0.05)")
    else:
        print("  Result: No significant difference between classifiers")


def error_analysis(results_dict, class_names):
    """
    Analyze which PDF types are hardest to classify
    """
    print(f"\n{'='*70}")
    print("Error Analysis: Classification Difficulty by PDF Type")
    print(f"{'='*70}")

    for clf_name, results in results_dict.items():
        y_true = results['y_true']
        y_pred = results['y_pred']

        print(f"\n{clf_name}:")
        print("-" * 60)

        # Per-class metrics
        precision, recall, f1, support = precision_recall_fscore_support(
            y_true, y_pred, average=None, zero_division=0
        )

        for i, class_name in enumerate(class_names):
            print(f"{class_name:12s}: Precision={precision[i]:.4f}, "
                  f"Recall={recall[i]:.4f}, F1={f1[i]:.4f}, "
                  f"Support={support[i]}")

        # Identify most confused pairs
        cm = confusion_matrix(y_true, y_pred)
        np.fill_diagonal(cm, 0)  # Ignore correct predictions

        max_confusion = np.unravel_index(cm.argmax(), cm.shape)
        print(f"\nMost confused pair: {class_names[max_confusion[0]]} → "
              f"{class_names[max_confusion[1]]} ({cm[max_confusion]} times)")


def compare_with_previous_results():
    """
    Compare 4-class results with previous 2-class and 3-class results
    """
    print(f"\n{'='*70}")
    print("Performance Comparison: 2-Class vs 3-Class vs 4-Class")
    print(f"{'='*70}")

    print("\nNote: Results show accuracy trends as problem complexity increases")
    print("\n2-Class (Word vs Python):")
    print("  SVM: ~98-100% accuracy")
    print("  SGD: ~98-100% accuracy")

    print("\n3-Class (Word vs Google vs Python):")
    print("  SVM: 98.33% accuracy")
    print("  SGD: 100% accuracy")
    print("  Random Forest: 98.33% accuracy")
    print("  XGBoost: 100% accuracy")

    print("\n4-Class (Word vs Google vs Python vs HTML):")
    print("  See results above")

    print("\nExpected Trend:")
    print("  Accuracy typically decreases as number of classes increases")
    print("  More classes = more confusion opportunities")
    print("  HTML2PDF may introduce new challenges due to different rendering")


def main():
    """
    Main comprehensive analysis pipeline
    """
    # Load 4-class dataset
    X, y, class_names = load_4class_dataset(
        samples_per_class=100
    )

    # Define classifiers with optimized hyperparameters
    classifiers = {
        'SVM': SVC(kernel='rbf', C=1.0, gamma='scale', random_state=42),
        'SGD': SGDClassifier(loss='hinge', max_iter=1000, random_state=42),
        'Random Forest': RandomForestClassifier(
            n_estimators=200, max_depth=10, min_samples_split=2,
            min_samples_leaf=1, random_state=42, n_jobs=-1
        ),
        'XGBoost': xgb.XGBClassifier(
            n_estimators=50, max_depth=3, learning_rate=0.01,
            subsample=1.0, random_state=42, eval_metric='mlogloss',
            use_label_encoder=False
        )
    }

    # Train all classifiers with cross-validation
    print(f"\n{'='*70}")
    print("TRAINING ALL CLASSIFIERS WITH K-FOLD CROSS-VALIDATION")
    print(f"{'='*70}")

    results_dict = {}
    for clf_name, clf in classifiers.items():
        results = train_with_cv_metrics(clf, clf_name, X, y, n_folds=5)
        results_dict[clf_name] = results

    # Print comprehensive summary
    print(f"\n{'='*70}")
    print("4-CLASS CLASSIFICATION RESULTS SUMMARY")
    print(f"{'='*70}")

    print(f"\n{'Classifier':<20s} {'Accuracy':<15s} {'Train Time':<15s} {'Predict Time':<15s}")
    print("-" * 70)
    for clf_name, results in results_dict.items():
        acc_str = f"{results['mean_accuracy']:.4f} ± {results['std_accuracy']:.4f}"
        train_str = f"{results['mean_train_time']:.2f}s ± {results['std_train_time']:.2f}s"
        pred_str = f"{results['mean_predict_time']:.4f}s"
        print(f"{clf_name:<20s} {acc_str:<15s} {train_str:<15s} {pred_str:<15s}")

    # Print confusion matrices
    print(f"\n{'='*70}")
    print("CONFUSION MATRICES")
    print(f"{'='*70}")

    for clf_name, results in results_dict.items():
        print_confusion_matrix(results['y_true'], results['y_pred'],
                              class_names, clf_name)

    # Statistical significance tests
    statistical_significance_tests(results_dict)

    # Error analysis
    error_analysis(results_dict, class_names)

    # Comparison with previous results
    compare_with_previous_results()

    # Computational performance summary
    print(f"\n{'='*70}")
    print("COMPUTATIONAL PERFORMANCE SUMMARY")
    print(f"{'='*70}")

    print(f"\n{'Classifier':<20s} {'Total Train Time':<20s} {'Speed Ranking':<15s}")
    print("-" * 70)

    # Sort by train time
    sorted_by_time = sorted(results_dict.items(),
                           key=lambda x: x[1]['total_train_time'])

    for rank, (clf_name, results) in enumerate(sorted_by_time, 1):
        time_str = f"{results['total_train_time']:.2f}s"
        print(f"{clf_name:<20s} {time_str:<20s} #{rank}")

    # Best performer overall
    best_clf = max(results_dict.items(), key=lambda x: x[1]['mean_accuracy'])
    print(f"\nBest Overall Performer: {best_clf[0]} "
          f"({best_clf[1]['mean_accuracy']:.4f} accuracy)")

    # Fastest classifier
    fastest_clf = min(results_dict.items(), key=lambda x: x[1]['total_train_time'])
    print(f"Fastest Classifier: {fastest_clf[0]} "
          f"({fastest_clf[1]['total_train_time']:.2f}s total train time)")

    print(f"\n{'='*70}")
    print("TASK 5.5 COMPREHENSIVE ANALYSIS COMPLETE")
    print(f"{'='*70}")

    print("\nDeliverables Generated:")
    print("  ✓ 4-class classification results")
    print("  ✓ K-fold cross-validation (5 folds)")
    print("  ✓ Comprehensive performance metrics")
    print("  ✓ Confusion matrices for all classifiers")
    print("  ✓ Statistical significance tests")
    print("  ✓ Error analysis by PDF type")
    print("  ✓ Computational performance measurements")
    print("  ✓ Comparison with 2-class and 3-class results")

    return results_dict


if __name__ == "__main__":
    results = main()
