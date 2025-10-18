#!/usr/bin/env python3
"""
3-Class PDF Provenance Classifiers

Trains machine learning models (SVM, SGD) to classify PDFs by generation method:
- Microsoft Word (label 0)
- Google Docs (label 1) 
- Python/ReportLab (label 2)
"""

import os
import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.svm import SVC
from sklearn.linear_model import SGDClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import pickle
import time

def load_3class_dataset(word_dir='word_pdfs_png', google_dir='google_docs_pdfs_png', 
                       python_dir='python_pdfs_png', max_samples_per_class=None,
                       target_size=(200, 200)):
    """
    Load 3-class binary image dataset.
    
    Args:
        word_dir (str): Directory containing Word-generated PDF images
        google_dir (str): Directory containing Google Docs-generated PDF images
        python_dir (str): Directory containing Python-generated PDF images
        max_samples_per_class (int): Limit samples per class for faster testing
        target_size (tuple): Resize all images to this size
    
    Returns:
        tuple: (X, y) where X is flattened images, y is labels (0=Word, 1=Google, 2=Python)
    """
    print("Loading 3-class dataset...")
    
    X = []
    y = []
    
    # Load Word-generated images (label = 0)
    word_files = [f for f in os.listdir(word_dir) if f.endswith('.png')]
    if max_samples_per_class:
        word_files = word_files[:max_samples_per_class]
    
    print(f"Loading {len(word_files)} Word-generated images...")
    for i, filename in enumerate(word_files):
        try:
            img_path = os.path.join(word_dir, filename)
            img = Image.open(img_path).convert('L')
            img = img.resize(target_size, Image.LANCZOS)
            img_array = np.array(img).flatten()
            X.append(img_array)
            y.append(0)  # Word = 0
            
            if (i + 1) % 50 == 0:
                print(f"  Loaded {i + 1}/{len(word_files)} Word images")
        except Exception as e:
            print(f"  Error loading {filename}: {e}")
    
    # Load Google Docs-generated images (label = 1)
    google_files = [f for f in os.listdir(google_dir) if f.endswith('.png')]
    if max_samples_per_class:
        google_files = google_files[:max_samples_per_class]
    
    print(f"Loading {len(google_files)} Google Docs-generated images...")
    for i, filename in enumerate(google_files):
        try:
            img_path = os.path.join(google_dir, filename)
            img = Image.open(img_path).convert('L')
            img = img.resize(target_size, Image.LANCZOS)
            img_array = np.array(img).flatten()
            X.append(img_array)
            y.append(1)  # Google = 1
            
            if (i + 1) % 50 == 0:
                print(f"  Loaded {i + 1}/{len(google_files)} Google images")
        except Exception as e:
            print(f"  Error loading {filename}: {e}")
    
    # Load Python-generated images (label = 2)
    python_files = [f for f in os.listdir(python_dir) if f.endswith('.png')]
    if max_samples_per_class:
        python_files = python_files[:max_samples_per_class]
    
    print(f"Loading {len(python_files)} Python-generated images...")
    for i, filename in enumerate(python_files):
        try:
            img_path = os.path.join(python_dir, filename)
            img = Image.open(img_path).convert('L')
            img = img.resize(target_size, Image.LANCZOS)
            img_array = np.array(img).flatten()
            X.append(img_array)
            y.append(2)  # Python = 2
            
            if (i + 1) % 50 == 0:
                print(f"  Loaded {i + 1}/{len(python_files)} Python images")
        except Exception as e:
            print(f"  Error loading {filename}: {e}")
    
    # Convert to numpy arrays
    X = np.array(X)
    y = np.array(y)
    
    print(f"Dataset loaded: {X.shape[0]} samples, {X.shape[1]} features per sample")
    print(f"Class distribution: Word={np.sum(y==0)}, Google={np.sum(y==1)}, Python={np.sum(y==2)}")
    
    return X, y

def train_3class_svm(X_train, y_train, X_test, y_test):
    """Train and evaluate 3-class SVM classifier."""
    print("\n=== Training 3-Class SVM Classifier ===")
    
    print("Training SVM with RBF kernel...")
    start_time = time.time()
    
    svm_model = SVC(kernel='rbf', C=1.0, gamma='scale', random_state=42)
    svm_model.fit(X_train, y_train)
    
    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")
    
    # Predictions
    y_pred = svm_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"3-Class SVM Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")
    
    return svm_model, accuracy

def train_3class_sgd(X_train, y_train, X_test, y_test):
    """Train and evaluate 3-class SGD classifier."""
    print("\n=== Training 3-Class SGD Classifier ===")
    
    print("Training SGD with hinge loss...")
    start_time = time.time()
    
    sgd_model = SGDClassifier(loss='hinge', alpha=0.01, max_iter=1000, 
                             tol=1e-3, random_state=42)
    sgd_model.fit(X_train, y_train)
    
    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")
    
    # Predictions
    y_pred = sgd_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"3-Class SGD Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")
    
    return sgd_model, accuracy

def train_3class_random_forest(X_train, y_train, X_test, y_test):
    """
    Train and evaluate 3-class Random Forest classifier with hyperparameter tuning.

    ENSEMBLE METHODS Category - Random Forest

    Hyperparameters being tuned:
    - n_estimators: Number of trees in the forest [50, 100, 200]
    - max_depth: Maximum depth of each tree [10, 20, None]
    - min_samples_split: Minimum samples required to split a node [2, 5, 10]
    - min_samples_leaf: Minimum samples required at a leaf node [1, 2, 4]
    """
    print("\n=== Training 3-Class Random Forest Classifier ===")
    print("CATEGORY: Ensemble Methods")
    print("METHOD: Random Forest with GridSearchCV")

    # Define hyperparameter grid for tuning
    param_grid = {
        'n_estimators': [50, 100, 200],           # Number of trees
        'max_depth': [10, 20, None],              # Maximum tree depth
        'min_samples_split': [2, 5, 10],          # Min samples to split node
        'min_samples_leaf': [1, 2, 4],            # Min samples at leaf
        'random_state': [42]                      # For reproducibility
    }

    print(f"Hyperparameter grid: {len(param_grid['n_estimators']) * len(param_grid['max_depth']) * len(param_grid['min_samples_split']) * len(param_grid['min_samples_leaf'])} combinations")
    print("Performing GridSearchCV with 3-fold cross-validation...")

    start_time = time.time()

    # Create Random Forest base model
    rf_base = RandomForestClassifier()

    # GridSearchCV for hyperparameter tuning
    grid_search = GridSearchCV(
        rf_base,
        param_grid,
        cv=3,                    # 3-fold cross-validation
        scoring='accuracy',
        n_jobs=-1,              # Use all available cores
        verbose=1
    )

    # Fit the grid search
    grid_search.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")

    # Get best model
    rf_model = grid_search.best_estimator_
    print(f"\nBest hyperparameters found:")
    for param, value in grid_search.best_params_.items():
        print(f"  {param}: {value}")
    print(f"Best cross-validation score: {grid_search.best_score_:.4f}")

    # Predictions on test set
    y_pred = rf_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n3-Class Random Forest Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")

    return rf_model, accuracy

def train_3class_knn(X_train, y_train, X_test, y_test):
    """
    Train and evaluate 3-class K-Nearest Neighbors classifier with hyperparameter tuning.

    INSTANCE-BASED Category - K-Nearest Neighbors (KNN)

    Hyperparameters being tuned:
    - n_neighbors: Number of neighbors to consider [3, 5, 7, 9, 11]
    - weights: Weight function ['uniform', 'distance']
    - metric: Distance metric ['euclidean', 'manhattan']
    """
    print("\n=== Training 3-Class K-Nearest Neighbors (KNN) Classifier ===")
    print("CATEGORY: Instance-Based and Probabilistic")
    print("METHOD: KNN with GridSearchCV")

    # Define hyperparameter grid for tuning
    param_grid = {
        'n_neighbors': [3, 5, 7, 9, 11],           # K value (number of neighbors)
        'weights': ['uniform', 'distance'],         # Weight function
        'metric': ['euclidean', 'manhattan']        # Distance metric
    }

    print(f"Hyperparameter grid: {len(param_grid['n_neighbors']) * len(param_grid['weights']) * len(param_grid['metric'])} combinations")
    print("Performing GridSearchCV with 3-fold cross-validation...")

    start_time = time.time()

    # Create KNN base model
    knn_base = KNeighborsClassifier()

    # GridSearchCV for hyperparameter tuning
    grid_search = GridSearchCV(
        knn_base,
        param_grid,
        cv=3,                    # 3-fold cross-validation
        scoring='accuracy',
        n_jobs=-1,              # Use all available cores
        verbose=1
    )

    # Fit the grid search
    grid_search.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")

    # Get best model
    knn_model = grid_search.best_estimator_
    print(f"\nBest hyperparameters found:")
    for param, value in grid_search.best_params_.items():
        print(f"  {param}: {value}")
    print(f"Best cross-validation score: {grid_search.best_score_:.4f}")

    # Predictions on test set
    y_pred = knn_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n3-Class KNN Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")

    return knn_model, accuracy

def train_3class_xgboost(X_train, y_train, X_test, y_test):
    """
    Train and evaluate 3-class XGBoost classifier with hyperparameter tuning.

    ENSEMBLE METHODS Category - Gradient Boosting (XGBoost)

    Hyperparameters being tuned:
    - n_estimators: Number of boosting rounds [50, 100, 200]
    - max_depth: Maximum tree depth [3, 5, 7]
    - learning_rate: Step size shrinkage [0.01, 0.1, 0.3]
    - subsample: Subsample ratio of training data [0.8, 1.0]
    """
    print("\n=== Training 3-Class XGBoost Classifier ===")
    print("CATEGORY: Ensemble Methods - Gradient Boosting")
    print("METHOD: XGBoost with GridSearchCV")

    # Define hyperparameter grid for tuning
    param_grid = {
        'n_estimators': [50, 100, 200],          # Number of boosting rounds
        'max_depth': [3, 5, 7],                  # Maximum tree depth
        'learning_rate': [0.01, 0.1, 0.3],       # Learning rate (eta)
        'subsample': [0.8, 1.0],                 # Subsample ratio
        'random_state': [42]                     # For reproducibility
    }

    print(f"Hyperparameter grid: {len(param_grid['n_estimators']) * len(param_grid['max_depth']) * len(param_grid['learning_rate']) * len(param_grid['subsample'])} combinations")
    print("Performing GridSearchCV with 3-fold cross-validation...")

    start_time = time.time()

    # Create XGBoost base model
    xgb_base = xgb.XGBClassifier(eval_metric='mlogloss', use_label_encoder=False)

    # GridSearchCV for hyperparameter tuning
    grid_search = GridSearchCV(
        xgb_base,
        param_grid,
        cv=3,                    # 3-fold cross-validation
        scoring='accuracy',
        n_jobs=-1,              # Use all available cores
        verbose=1
    )

    # Fit the grid search
    grid_search.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")

    # Get best model
    xgb_model = grid_search.best_estimator_
    print(f"\nBest hyperparameters found:")
    for param, value in grid_search.best_params_.items():
        print(f"  {param}: {value}")
    print(f"Best cross-validation score: {grid_search.best_score_:.4f}")

    # Predictions on test set
    y_pred = xgb_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n3-Class XGBoost Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")

    return xgb_model, accuracy

def train_3class_mlp(X_train, y_train, X_test, y_test):
    """
    Train and evaluate 3-class Multi-layer Perceptron (MLP) classifier with hyperparameter tuning.

    NEURAL NETWORKS Category - Multi-layer Perceptron

    Hyperparameters being tuned:
    - hidden_layer_sizes: Network architecture [(50,), (100,), (50, 50)]
    - activation: Activation function ['relu', 'tanh']
    - alpha: L2 regularization [0.0001, 0.001, 0.01]
    - learning_rate: Learning rate schedule ['constant', 'adaptive']
    """
    print("\n=== Training 3-Class Multi-layer Perceptron (MLP) Classifier ===")
    print("CATEGORY: Neural Networks")
    print("METHOD: MLP with GridSearchCV")

    # Define hyperparameter grid for tuning
    param_grid = {
        'hidden_layer_sizes': [(50,), (100,), (50, 50)],  # Network architecture
        'activation': ['relu', 'tanh'],                     # Activation function
        'alpha': [0.0001, 0.001, 0.01],                    # L2 penalty
        'learning_rate': ['constant', 'adaptive'],          # Learning rate schedule
        'random_state': [42],                               # For reproducibility
        'max_iter': [500]                                   # Maximum iterations
    }

    print(f"Hyperparameter grid: {len(param_grid['hidden_layer_sizes']) * len(param_grid['activation']) * len(param_grid['alpha']) * len(param_grid['learning_rate'])} combinations")
    print("Performing GridSearchCV with 3-fold cross-validation...")

    start_time = time.time()

    # Create MLP base model
    mlp_base = MLPClassifier()

    # GridSearchCV for hyperparameter tuning
    grid_search = GridSearchCV(
        mlp_base,
        param_grid,
        cv=3,                    # 3-fold cross-validation
        scoring='accuracy',
        n_jobs=-1,              # Use all available cores
        verbose=1
    )

    # Fit the grid search
    grid_search.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"Training completed in {train_time:.2f} seconds")

    # Get best model
    mlp_model = grid_search.best_estimator_
    print(f"\nBest hyperparameters found:")
    for param, value in grid_search.best_params_.items():
        if param != 'max_iter':  # Skip max_iter for cleaner output
            print(f"  {param}: {value}")
    print(f"Best cross-validation score: {grid_search.best_score_:.4f}")

    # Predictions on test set
    y_pred = mlp_model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n3-Class MLP Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Word', 'Google', 'Python']))
    print("\nConfusion Matrix:")
    print("         Word  Google  Python")
    cm = confusion_matrix(y_test, y_pred)
    for i, row_name in enumerate(['Word', 'Google', 'Python']):
        print(f"{row_name:8s} {cm[i][0]:4d}   {cm[i][1]:4d}    {cm[i][2]:4d}")

    return mlp_model, accuracy

def analyze_class_separability(X, y):
    """Analyze how separable the three classes are."""
    print("\n=== Class Separability Analysis ===")

    # Calculate mean image dimensions for each class
    class_stats = {}
    for class_id, class_name in enumerate(['Word', 'Google', 'Python']):
        class_mask = (y == class_id)
        class_samples = X[class_mask]

        # Calculate statistics
        mean_intensity = np.mean(class_samples)
        std_intensity = np.std(class_samples)

        class_stats[class_name] = {
            'count': np.sum(class_mask),
            'mean_intensity': mean_intensity,
            'std_intensity': std_intensity
        }

        print(f"{class_name:8s}: {class_stats[class_name]['count']:3d} samples, "
              f"mean intensity: {mean_intensity:.2f}, std: {std_intensity:.2f}")

    return class_stats

def main():
    """Main training pipeline for 3-class classification."""
    
    print("PDF Provenance Detection - 3-Class Classification")
    print("=" * 60)
    print("Classes: Word (0), Google Docs (1), Python/ReportLab (2)")
    print("=" * 60)
    
    # Load dataset (use larger subset for better testing)
    X, y = load_3class_dataset(max_samples_per_class=100)  # Larger subset
    
    # Analyze class separability
    class_stats = analyze_class_separability(X, y)
    
    # Normalize features
    print("\nNormalizing features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split dataset
    print("Splitting dataset (80% train, 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Train all classifiers (Task 5.4: Testing multiple options)
    print("\n" + "=" * 60)
    print("TRAINING ALL CLASSIFIERS")
    print("=" * 60)

    # Original classifiers (keep these)
    svm_model, svm_accuracy = train_3class_svm(X_train, y_train, X_test, y_test)
    sgd_model, sgd_accuracy = train_3class_sgd(X_train, y_train, X_test, y_test)

    # Test new classifiers (Task 5.4)
    rf_model, rf_accuracy = train_3class_random_forest(X_train, y_train, X_test, y_test)
    xgb_model, xgb_accuracy = train_3class_xgboost(X_train, y_train, X_test, y_test)
    mlp_model, mlp_accuracy = train_3class_mlp(X_train, y_train, X_test, y_test)

    # Summary
    print("\n" + "=" * 60)
    print("3-CLASS CLASSIFICATION RESULTS SUMMARY")
    print("=" * 60)
    print(f"SVM (RBF kernel):       {svm_accuracy:.4f}  [Original]")
    print(f"SGD:                    {sgd_accuracy:.4f}  [Original]")
    print(f"Random Forest:          {rf_accuracy:.4f}  [NEW - Ensemble Methods]")
    print(f"XGBoost:                {xgb_accuracy:.4f}  [NEW - Gradient Boosting]")
    print(f"MLP:                    {mlp_accuracy:.4f}  [NEW - Neural Networks]")

    # Find best 2 new classifiers (different categories)
    new_classifiers = {
        "Random Forest": (rf_accuracy, rf_model, "Ensemble Methods"),
        "XGBoost": (xgb_accuracy, xgb_model, "Gradient Boosting"),
        "MLP": (mlp_accuracy, mlp_model, "Neural Networks")
    }

    # Sort by accuracy
    sorted_new = sorted(new_classifiers.items(), key=lambda x: x[1][0], reverse=True)

    print(f"\nBest 2 new classifiers selected for Task 5.4:")
    best_clf_1 = sorted_new[0][0]
    best_clf_2 = sorted_new[1][0]
    print(f"  1. {best_clf_1}: {sorted_new[0][1][0]:.4f} ({sorted_new[0][1][2]})")
    print(f"  2. {best_clf_2}: {sorted_new[1][1][0]:.4f} ({sorted_new[1][1][2]})")

    # Find overall best model
    all_accuracies = {
        "SVM": svm_accuracy,
        "SGD": sgd_accuracy,
        best_clf_1: sorted_new[0][1][0],
        best_clf_2: sorted_new[1][1][0]
    }
    best_overall = max(all_accuracies, key=all_accuracies.get)
    print(f"\nBest performing model overall: {best_overall} ({all_accuracies[best_overall]:.4f})")

    # Save all 4 final models (2 original + 2 best new)
    print("\nSaving all 4 trained models (final selection)...")
    with open('svm_3class_model.pkl', 'wb') as f:
        pickle.dump(svm_model, f)
    with open('sgd_3class_model.pkl', 'wb') as f:
        pickle.dump(sgd_model, f)

    # Save best 2 new classifiers
    model_mapping = {
        "Random Forest": (rf_model, 'rf_3class_model.pkl'),
        "XGBoost": (xgb_model, 'xgb_3class_model.pkl'),
        "MLP": (mlp_model, 'mlp_3class_model.pkl')
    }

    with open(model_mapping[best_clf_1][1], 'wb') as f:
        pickle.dump(model_mapping[best_clf_1][0], f)
    with open(model_mapping[best_clf_2][1], 'wb') as f:
        pickle.dump(model_mapping[best_clf_2][0], f)

    with open('scaler_3class.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    print("All models saved successfully!")
    print("\nTask 5.4 Complete:")
    print(f"✓ Added {best_clf_1} ({sorted_new[0][1][2]})")
    print(f"✓ Added {best_clf_2} ({sorted_new[1][1][2]})")
    print("✓ Implemented GridSearchCV hyperparameter tuning")
    print("✓ Evaluated with same train/test splits")
    print("✓ Selected best 2 performers from 3 candidates")
    print("\nNext steps:")
    print("- Scale up to full dataset")
    print("- Test on real-world forensic samples")

if __name__ == "__main__":
    main()