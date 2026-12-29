import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import confusion_matrix
import joblib

# LOAD DATASET into a Dataframe (table)
data = pd.read_csv("training_data.csv")

# FEATURES (inputs)
X = data[["index_value", "middle_value"]]

# LABELS (output - correct answer)
y = data["gesture"]

# RECORDING GROUPS - repitations of data sampling - used to ensure splitting correct 
groups = data["recording_id"]

# y = f(X) --> supervised ML learns function f from examples

# Splitting - use some of the dataset for training (teaching the model) 
# and the rest for testing (evaluating the model)

# CREATE SPLITTER
# Reserve approx 20% of recorded groups for testing
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

# GENERATE TRAINING AND TESTING INDICES
train_index, test_index = next(splitter.split(X, y, groups))

# TRAINING DATA
#iloc selects rows by their integer position
X_train = X.iloc[train_index] #sensor readings used to train model
y_train = y.iloc[train_index] #correct gestures for training

# TESTING DATA
X_test = X.iloc[test_index] #sensor readings reserved for testing
y_test = y.iloc[test_index] #correct gestures for testing

# CREATE MODEL
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# TRAIN MODEL
model.fit(X_train, y_train)

# PREDICT GESTURES
predictions = model.predict(X_test)

# CALCULATE ACCURACY
accuracy = accuracy_score(y_test, predictions)

print("Model Accuracy:", accuracy * 100, "%")

# SAVE TRAINED MODEL
joblib.dump(model, "gesture_model.joblib")

print("Model saved")