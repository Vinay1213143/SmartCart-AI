"""Small, real content-based recommendation pipeline using TF-IDF and cosine similarity."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import Product

def similar_products(product, limit=5):
    items=list(Product.objects.filter(is_active=True).exclude(pk=product.pk))
    if not items: return Product.objects.none()
    corpus=[f"{p.name} {p.description} {p.category.name}" for p in [product]+items]
    matrix=TfidfVectorizer(stop_words="english").fit_transform(corpus)
    scores=cosine_similarity(matrix[0:1],matrix[1:]).flatten()
    ranked=sorted(zip(scores,items),key=lambda x:x[0],reverse=True)
    return [p for score,p in ranked[:limit] if score>0]
