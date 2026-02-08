import sqlite3
import pandas as pd

conn = sqlite3.connect("school.db")
query = """
SELECT arabic, french, english, math, physics, islamic, science, result
FROM grades
"""
df = pd.read_sql_query(query, conn)
conn.close()

# عرض أول 5 صفوف للتأكد
print(df.head())
# تحويل النص إلى أرقام: "ناجح"=1, "راسب"=0
df['result'] = df['result'].map({'ناجح': 1, 'راسب': 0})

X = df[['arabic', 'french', 'english', 'math', 'physics', 'islamic', 'science']]
y = df['result']
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score
import joblib

# تقسيم البيانات
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# إنشاء نموذج Decision Tree
model = DecisionTreeClassifier(max_depth=5, random_state=42)
model.fit(X_train, y_train)

# تقييم الدقة
y_pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, y_pred))

# حفظ النموذج
joblib.dump(model, "dt_model.pkl")
print("تم حفظ النموذج Decision Tree بنجاح ✅")
