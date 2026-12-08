"""5-fold cross validation, since the dataset is too small for a single fixed test split."""
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from model import build_model, load_data

df = load_data()
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
pred = cross_val_predict(build_model(), df["text"], df["service"], cv=cv)

labels = sorted(df["service"].unique())
print(classification_report(df["service"], pred, labels=labels))
print("Confusion matrix (rows = true, cols = predicted):", labels)
print(confusion_matrix(df["service"], pred, labels=labels))

wrong = df[df["service"] != pred].assign(predicted=pred[df["service"] != pred])
print("\nMisclassified examples:")
print(wrong.to_string(index=False))
