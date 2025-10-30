#import libraries

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import MinMaxScaler
from scipy.spatial.distance import cdist

# Load datasets
df_measured = pd.read_csv("C:\\Users\\js23acc\\Desktop\\Machine_learning\\Results (gelled) 4.csv")
df_full_design = pd.read_csv("C:\\Users\\js23acc\\Desktop\\all_possible_polymers_9_levels.csv")

# Identify measured vs unmeasured (# Find points in the full design that are NOT in the measured set)
is_measured = df_full_design.apply(tuple, axis=1).isin(df_measured.apply(tuple, axis=1))
df_unmeasured = df_full_design.loc[~is_measured].reset_index(drop=True)

# prepare inputs
X_measured = df_measured.iloc[:, :5].values
X_unmeasured = df_unmeasured.values

# prepare outputs
y_regression = df_measured[["Max DS (%)", "Yield (%)"]].values
y_transparency = df_measured["Transparent at Max DS?"].map({"Y": 1, "N": 0}).values

# --- Train regression models and compute normalized uncertainties ---
regression_models = []
normalized_uncertainties = []
target_stds = np.std(y_regression, axis=0)
scaler = MinMaxScaler()

for i in range(y_regression.shape[1]):
    model = make_pipeline(StandardScaler(), RandomForestRegressor(n_estimators=100, random_state=42))
    model.fit(X_measured, y_regression[:, i])
    regression_models.append(model)
    
    rf = model.named_steps['randomforestregressor']
    all_tree_preds = np.stack([
        tree.predict(model.named_steps['standardscaler'].transform(X_unmeasured)) for tree in rf.estimators_
    ])
    std_dev_per_point = np.std(all_tree_preds, axis=0)

    # Normalize uncertainty by the target's standard deviation
    normalized_uncertainty = std_dev_per_point / target_stds[i]
    # Scale to [0, 1]
    reg_u = scaler.fit_transform(normalized_uncertainty.reshape(-1, 1)).flatten()
    normalized_uncertainties.append(reg_u)

# --- Train classifier for transparency and compute uncertainty ---
classifier_model = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=100, random_state=42))
classifier_model.fit(X_measured, y_transparency)

proba_transparent = classifier_model.predict_proba(X_unmeasured)[:, 1]
classifier_uncertainty_raw = 1 - np.abs(proba_transparent - 0.5)  # max at p = 0.5
clf_u = scaler.fit_transform(classifier_uncertainty_raw.reshape(-1, 1)).flatten()

# --- Combine uncertainties with weighting ---
# 0.25 for each regression, 0.5 for classifier
total_uncertainty = 0.25 * normalized_uncertainties[0] + \
                    0.25 * normalized_uncertainties[1] + \
                    0.5 * clf_u

# --- Select k diverse and uncertain candidates ---
k = 4
selected_indices = []
remaining_indices = list(range(len(X_unmeasured)))

# Select the most uncertain point first
first_index = int(np.argmax(total_uncertainty))
selected_indices.append(first_index)
remaining_indices.remove(first_index)

# Select remaining points based on uncertainty + diversity
for _ in range(k - 1):
    selected_points = X_unmeasured[selected_indices]
    remaining_points = X_unmeasured[remaining_indices]
    
    distances = cdist(remaining_points, selected_points)
    min_distances = distances.min(axis=1)
    
    candidate_scores = total_uncertainty[remaining_indices] + min_distances
    next_index_in_remaining = int(np.argmax(candidate_scores))
    next_index = remaining_indices[next_index_in_remaining]
    
    selected_indices.append(next_index)
    remaining_indices.remove(next_index)

# --- Output selected candidates with model-derived info ---
selected_samples = df_unmeasured.iloc[selected_indices].copy()
selected_samples["Reg Uncertainty 1"] = normalized_uncertainties[0][selected_indices]
selected_samples["Reg Uncertainty 2"] = normalized_uncertainties[1][selected_indices]
selected_samples["Classifier Uncertainty"] = clf_u[selected_indices]
selected_samples["Transparency Probability"] = proba_transparent[selected_indices]
selected_samples["Total Uncertainty"] = total_uncertainty[selected_indices]

# Print and save
print(selected_samples)














    
    remaining_indices.remove(next_index)