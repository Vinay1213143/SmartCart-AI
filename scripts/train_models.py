"""Train a TF-IDF product similarity artefact from the current product catalogue."""
import os, joblib
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
import django
django.setup()
from sklearn.feature_extraction.text import TfidfVectorizer
from store.models import Product
products=list(Product.objects.filter(is_active=True).select_related("category"))
texts=[f"{p.name} {p.description} {p.category.name}" for p in products]
if len(texts)<2:
    print("Add at least two products before training."); raise SystemExit(0)
vectorizer=TfidfVectorizer(stop_words="english")
matrix=vectorizer.fit_transform(texts)
os.makedirs("ml_models",exist_ok=True)
joblib.dump({"vectorizer":vectorizer,"matrix":matrix,"product_ids":[p.id for p in products]},"ml_models/product_tfidf.joblib")
print(f"Saved TF-IDF model for {len(products)} products.")
