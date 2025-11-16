"""
Basic usage examples for Flask-SuperCache.

Run this file to see Flask-SuperCache in action!
"""

import time
from flask import Flask
from flask_supercache import cached_query, setup_cache

# Create Flask app
app = Flask(__name__)

# Configure cache (optional - will use filesystem fallback)
app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/0'
cache = setup_cache(app)


# Example 1: Basic LRU cache with TTL
@cached_query(maxsize=100, ttl_seconds=5)
def expensive_computation(n):
    """Simulate expensive operation."""
    print(f"  → Computing fibonacci({n})...")
    time.sleep(0.5)  # Simulate slow operation

    # Calculate fibonacci
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


# Example 2: Database query caching (simulated)
class FakeUser:
    def __init__(self, id, name):
        self.id = id
        self.name = name


@cached_query(maxsize=1000, ttl_seconds=300)
def get_user_by_id(user_id):
    """Simulate database query."""
    print(f"  → Database query for user {user_id}...")
    time.sleep(0.1)  # Simulate DB latency
    return FakeUser(user_id, f"User {user_id}")


# Example 3: Flask-Caching integration
@app.route('/products')
def products():
    """Example route using Flask-Caching."""
    products = cache.get('products_list')
    if products is None:
        print("  → Fetching products from database...")
        time.sleep(0.5)
        products = ['Product 1', 'Product 2', 'Product 3']
        cache.set('products_list', products, timeout=60)
    else:
        print("  ✓ Using cached products")
    return {'products': products}


def demo_basic_caching():
    """Demonstrate basic LRU caching with TTL."""
    print("\n" + "=" * 70)
    print("DEMO 1: Basic LRU Caching with TTL")
    print("=" * 70)

    # First call - cache miss
    print("\n1. First call (cache miss):")
    start = time.time()
    result1 = expensive_computation(10)
    elapsed1 = time.time() - start
    print(f"  Result: {result1}, Time: {elapsed1:.3f}s")

    # Second call - cache hit
    print("\n2. Second call (cache hit):")
    start = time.time()
    result2 = expensive_computation(10)
    elapsed2 = time.time() - start
    print(f"  Result: {result2}, Time: {elapsed2:.3f}s")
    print(f"  → {elapsed1 / elapsed2:.0f}x faster!")

    # Wait for TTL to expire
    print("\n3. Waiting 6 seconds for cache to expire...")
    time.sleep(6)

    # Third call - cache expired
    print("\n4. Third call after TTL (cache miss):")
    start = time.time()
    result3 = expensive_computation(10)
    elapsed3 = time.time() - start
    print(f"  Result: {result3}, Time: {elapsed3:.3f}s")

    # Show cache stats
    print("\n5. Cache statistics:")
    info = expensive_computation.cache_info()
    print(f"  Hits: {info.hits}, Misses: {info.misses}")
    print(f"  Hit Rate: {info.hits / (info.hits + info.misses) * 100:.1f}%")
    print(f"  Cache Size: {info.currsize}/{info.maxsize}")


def demo_database_caching():
    """Demonstrate database query caching."""
    print("\n" + "=" * 70)
    print("DEMO 2: Database Query Caching")
    print("=" * 70)

    # Fetch same user 5 times
    print("\n1. Fetching user 5 times:")
    for i in range(5):
        user = get_user_by_id(123)
        print(f"  Call {i + 1}: {user.name}")

    # Show stats
    print("\n2. Cache statistics:")
    info = get_user_by_id.cache_info()
    print(f"  Hits: {info.hits}, Misses: {info.misses}")
    print(f"  Cache saved {info.hits} database queries!")


def demo_flask_caching():
    """Demonstrate Flask-Caching integration."""
    print("\n" + "=" * 70)
    print("DEMO 3: Flask-Caching Integration")
    print("=" * 70)

    with app.app_context():
        print("\n1. First request (cache miss):")
        products()

        print("\n2. Second request (cache hit):")
        products()

        print("\n3. Clear cache:")
        cache.clear()
        print("  → Cache cleared")

        print("\n4. Third request (cache miss after clear):")
        products()


def demo_manual_invalidation():
    """Demonstrate manual cache invalidation."""
    print("\n" + "=" * 70)
    print("DEMO 4: Manual Cache Invalidation")
    print("=" * 70)

    print("\n1. Cache some data:")
    expensive_computation(5)
    expensive_computation(10)
    expensive_computation(15)

    print("\n2. Cache stats:")
    info = expensive_computation.cache_info()
    print(f"  Cached items: {info.currsize}")

    print("\n3. Clear cache manually:")
    expensive_computation.cache_clear()
    print("  → Cache cleared")

    print("\n4. Cache stats after clear:")
    info = expensive_computation.cache_info()
    print(f"  Cached items: {info.currsize}")


if __name__ == '__main__':
    print("\n🚀 Flask-SuperCache Demo")
    print("=" * 70)

    # Run all demos
    demo_basic_caching()
    demo_database_caching()
    demo_flask_caching()
    demo_manual_invalidation()

    print("\n" + "=" * 70)
    print("✨ Demo complete! Try experimenting with different settings.")
    print("=" * 70 + "\n")
