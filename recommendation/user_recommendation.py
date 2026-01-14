import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
import pickle

# Set random seed for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

# ============================================
# 1. GENERATE DUMMY DATA
# ============================================

def generate_dummy_data(n_samples=10000):
    """
    Generate synthetic user-post interaction data
    """
    data = []
    
    # Categories
    categories = ['food', 'tech', 'sports', 'travel', 'music']
    
    for i in range(n_samples):
        # User features
        user_age = np.random.randint(18, 60)
        user_interests = np.random.choice([0, 1], size=len(categories))  # one-hot
        
        # Post features
        post_category = np.random.choice([0, 1], size=len(categories))  # one-hot
        post_engagement = np.random.uniform(0, 1)
        post_recency = np.random.uniform(0, 1)
        
        # Generate label (1=like, 0=skip)
        # Simple rule: user likes posts in their interest categories
        overlap = np.sum(user_interests * post_category)
        like_probability = 0.2 + (overlap * 0.6) + (post_engagement * 0.2)
        label = 1 if np.random.random() < like_probability else 0
        
        data.append({
            'user_age': user_age,
            'user_interests': user_interests,
            'post_category': post_category,
            'post_engagement': post_engagement,
            'post_recency': post_recency,
            'label': label
        })
    
    return data

# ============================================
# 2. PREPARE DATA FOR TRAINING
# ============================================

def prepare_data(data):
    """Convert data into training format"""
    
    # User features
    user_age = np.array([d['user_age'] for d in data]) / 60.0  # normalize
    user_interests = np.array([d['user_interests'] for d in data])
    
    # Post features
    post_category = np.array([d['post_category'] for d in data])
    post_engagement = np.array([d['post_engagement'] for d in data]).reshape(-1, 1)
    post_recency = np.array([d['post_recency'] for d in data]).reshape(-1, 1)
    
    # Labels
    labels = np.array([d['label'] for d in data])
    
    # Combine features
    user_features = {
        'user_age': user_age.reshape(-1, 1),
        'user_interests': user_interests
    }
    
    post_features = {
        'post_category': post_category,
        'post_engagement': post_engagement,
        'post_recency': post_recency
    }
    
    return user_features, post_features, labels

# ============================================
# 3. BUILD TWO-TOWER MODEL
# ============================================

def create_user_tower():
    """User embedding tower"""
    
    # Inputs
    age_input = tf.keras.Input(shape=(1,), name='user_age')
    interests_input = tf.keras.Input(shape=(5,), name='user_interests')
    
    # Concatenate
    concat = tf.keras.layers.Concatenate()([age_input, interests_input])
    
    # Dense layers
    x = tf.keras.layers.Dense(64, activation='relu')(concat)
    x = tf.keras.layers.Dense(32, activation='relu')(x)
    
    # Output: 16-dimensional embedding
    output = tf.keras.layers.Dense(16, activation=None, name='user_embedding')(x)
    
    # L2 normalize (important for dot product)
    output = tf.keras.layers.Lambda(lambda x: tf.nn.l2_normalize(x, axis=1))(output)
    
    model = tf.keras.Model(
        inputs={'user_age': age_input, 'user_interests': interests_input},
        outputs=output,
        name='user_tower'
    )
    
    return model

def create_post_tower():
    """Post embedding tower"""
    
    # Inputs
    category_input = tf.keras.Input(shape=(5,), name='post_category')
    engagement_input = tf.keras.Input(shape=(1,), name='post_engagement')
    recency_input = tf.keras.Input(shape=(1,), name='post_recency')
    
    # Concatenate
    concat = tf.keras.layers.Concatenate()([
        category_input, 
        engagement_input, 
        recency_input
    ])
    
    # Dense layers
    x = tf.keras.layers.Dense(64, activation='relu')(concat)
    x = tf.keras.layers.Dense(32, activation='relu')(x)
    
    # Output: 16-dimensional embedding
    output = tf.keras.layers.Dense(16, activation=None, name='post_embedding')(x)
    
    # L2 normalize
    output = tf.keras.layers.Lambda(lambda x: tf.nn.l2_normalize(x, axis=1))(output)
    
    model = tf.keras.Model(
        inputs={
            'post_category': category_input,
            'post_engagement': engagement_input,
            'post_recency': recency_input
        },
        outputs=output,
        name='post_tower'
    )
    
    return model

def create_two_tower_model():
    """Combined model for training"""
    
    # Create towers
    user_tower = create_user_tower()
    post_tower = create_post_tower()
    
    # Inputs
    user_inputs = user_tower.input
    post_inputs = post_tower.input
    
    # Get embeddings
    user_emb = user_tower(user_inputs)
    post_emb = post_tower(post_inputs)
    
    # Dot product similarity
    similarity = tf.keras.layers.Dot(axes=1, normalize=False)([user_emb, post_emb])
    
    # Sigmoid activation (probability)
    output = tf.keras.layers.Activation('sigmoid')(similarity)
    
    # Combined model
    model = tf.keras.Model(
        inputs=[user_inputs, post_inputs],
        outputs=output,
        name='two_tower_model'
    )
    
    return model, user_tower, post_tower

# ============================================
# 4. TRAIN MODEL
# ============================================

def train_model():
    """Train the two-tower model"""
    
    print("Generating dummy data...")
    data = generate_dummy_data(n_samples=10000)
    
    print("Preparing data...")
    user_features, post_features, labels = prepare_data(data)
    
    # Train/test split
    indices = np.arange(len(labels))
    train_idx, test_idx = train_test_split(indices, test_size=0.2, random_state=42)
    
    # Split data
    user_train = {k: v[train_idx] for k, v in user_features.items()}
    user_test = {k: v[test_idx] for k, v in user_features.items()}
    
    post_train = {k: v[train_idx] for k, v in post_features.items()}
    post_test = {k: v[test_idx] for k, v in post_features.items()}
    
    y_train = labels[train_idx]
    y_test = labels[test_idx]
    
    print("Building model...")
    model, user_tower, post_tower = create_two_tower_model()
    
    # Compile
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=['accuracy', tf.keras.metrics.AUC(name='auc')]
    )
    
    print("\nModel architecture:")
    model.summary()
    
    print("\nTraining model...")
    history = model.fit(
        [user_train, post_train],
        y_train,
        validation_data=([user_test, post_test], y_test),
        epochs=10,
        batch_size=256,
        verbose=1
    )
    
    # Evaluate
    print("\nEvaluating on test set...")
    test_loss, test_acc, test_auc = model.evaluate(
        [user_test, post_test], 
        y_test,
        verbose=0
    )
    
    print(f"\nTest Results:")
    print(f"  Loss: {test_loss:.4f}")
    print(f"  Accuracy: {test_acc:.4f}")
    print(f"  AUC: {test_auc:.4f}")
    
    # Save models
    print("\nSaving models...")
    user_tower.save('user_tower.h5')
    post_tower.save('post_tower.h5')
    model.save('two_tower_model.h5')
    
    print("Models saved!")
    
    return model, user_tower, post_tower

# ============================================
# 5. GENERATE EMBEDDINGS FOR POSTS
# ============================================

def generate_post_embeddings(post_tower, n_posts=100):
    """
    Pre-compute embeddings for a set of posts
    (In production, you'd do this for all posts in your database)
    """
    
    print(f"\nGenerating embeddings for {n_posts} posts...")
    
    posts = []
    categories = ['food', 'tech', 'sports', 'travel', 'music']
    
    for i in range(n_posts):
        # Random post features
        category_idx = np.random.randint(0, 5)
        post_category = np.zeros(5)
        post_category[category_idx] = 1
        
        post = {
            'post_id': i,
            'category': categories[category_idx],
            'post_category': post_category,
            'post_engagement': np.random.uniform(0, 1),
            'post_recency': np.random.uniform(0, 1)
        }
        posts.append(post)
    
    # Generate embeddings
    post_features = {
        'post_category': np.array([p['post_category'] for p in posts]),
        'post_engagement': np.array([p['post_engagement'] for p in posts]).reshape(-1, 1),
        'post_recency': np.array([p['post_recency'] for p in posts]).reshape(-1, 1)
    }
    
    post_embeddings = post_tower.predict(post_features, verbose=0)
    
    # Store embeddings with post metadata
    post_db = []
    for i, post in enumerate(posts):
        post_db.append({
            'post_id': post['post_id'],
            'category': post['category'],
            'embedding': post_embeddings[i]
        })
    
    # Save to file (in production, you'd save to Redis/database)
    with open('post_embeddings.pkl', 'wb') as f:
        pickle.dump(post_db, f)
    
    print(f"Generated embeddings for {len(post_db)} posts")
    print(f"Embedding dimension: {post_embeddings.shape[1]}")
    
    return post_db

# ============================================
# 6. QUERY MODEL FOR RECOMMENDATIONS
# ============================================

def get_recommendations_for_user(user_tower, user_profile, post_db, top_k=10):
    """
    Get top-k post recommendations for a user
    
    Args:
        user_tower: Trained user tower model
        user_profile: Dict with user features
        post_db: List of posts with pre-computed embeddings
        top_k: Number of recommendations to return
    """
    
    print("\n" + "="*50)
    print("GETTING RECOMMENDATIONS")
    print("="*50)
    
    # Prepare user features
    user_features = {
        'user_age': np.array([[user_profile['age'] / 60.0]]),
        'user_interests': np.array([user_profile['interests']])
    }
    
    print(f"\nUser Profile:")
    print(f"  Age: {user_profile['age']}")
    interests_str = [cat for cat, val in zip(
        ['food', 'tech', 'sports', 'travel', 'music'], 
        user_profile['interests']
    ) if val == 1]
    print(f"  Interests: {interests_str}")
    
    # Generate user embedding
    user_embedding = user_tower.predict(user_features, verbose=0)[0]
    print(f"\nUser embedding shape: {user_embedding.shape}")
    print(f"User embedding (first 5 dims): {user_embedding[:5]}")
    
    # Score all posts
    scores = []
    for post in post_db:
        # Dot product (similarity)
        score = np.dot(user_embedding, post['embedding'])
        scores.append({
            'post_id': post['post_id'],
            'category': post['category'],
            'score': score
        })
    
    # Sort by score
    scores.sort(key=lambda x: x['score'], reverse=True)
    
    # Return top-k
    print(f"\nTop {top_k} Recommendations:")
    print("-" * 50)
    for i, rec in enumerate(scores[:top_k], 1):
        print(f"{i}. Post #{rec['post_id']} | Category: {rec['category']:8s} | Score: {rec['score']:.4f}")
    
    return scores[:top_k]

def compare_two_users(user_tower, user1, user2, post_db):
    """
    Compare recommendations for two different users
    """
    
    print("\n" + "="*70)
    print("COMPARING TWO USERS")
    print("="*70)
    
    print("\n👤 USER 1:")
    recs1 = get_recommendations_for_user(user_tower, user1, post_db, top_k=5)
    
    print("\n👤 USER 2:")
    recs2 = get_recommendations_for_user(user_tower, user2, post_db, top_k=5)

def find_similar_posts(post_tower, target_post, all_posts, top_k=5):
    """
    Find posts similar to a target post
    """
    
    print("\n" + "="*50)
    print("FINDING SIMILAR POSTS")
    print("="*50)
    
    # Generate embedding for target post
    target_features = {
        'post_category': np.array([target_post['post_category']]),
        'post_engagement': np.array([[target_post['post_engagement']]]),
        'post_recency': np.array([[target_post['post_recency']]])
    }
    
    target_embedding = post_tower.predict(target_features, verbose=0)[0]
    
    print(f"\nTarget Post:")
    print(f"  Category: {target_post['category']}")
    print(f"  Engagement: {target_post['post_engagement']:.2f}")
    
    # Load post database
    with open('post_embeddings.pkl', 'rb') as f:
        post_db = pickle.load(f)
    
    # Score all posts
    scores = []
    for post in post_db:
        score = np.dot(target_embedding, post['embedding'])
        scores.append({
            'post_id': post['post_id'],
            'category': post['category'],
            'score': score
        })
    
    # Sort by similarity
    scores.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"\nTop {top_k} Similar Posts:")
    print("-" * 50)
    for i, rec in enumerate(scores[:top_k], 1):
        print(f"{i}. Post #{rec['post_id']} | Category: {rec['category']:8s} | Similarity: {rec['score']:.4f}")
    
    return scores[:top_k]

# ============================================
# 7. MAIN EXECUTION
# ============================================

def main():
    """Main execution flow"""
    
    print("="*70)
    print("TWO-TOWER RECOMMENDATION SYSTEM")
    print("="*70)
    
    # Step 1: Train model
    print("\n📚 STEP 1: Training Model")
    print("-" * 70)
    model, user_tower, post_tower = train_model()
    
    # Step 2: Generate post embeddings
    print("\n📊 STEP 2: Generating Post Embeddings")
    print("-" * 70)
    post_db = generate_post_embeddings(post_tower, n_posts=100)
    
    # Step 3: Example queries
    print("\n🔍 STEP 3: Example Queries")
    print("-" * 70)
    
    # Example User 1: Likes food and travel
    user1 = {
        'age': 28,
        'interests': np.array([1, 0, 0, 1, 0])  # food, travel
    }
    
    # Example User 2: Likes tech and music
    user2 = {
        'age': 35,
        'interests': np.array([0, 1, 0, 0, 1])  # tech, music
    }
    
    # Get recommendations
    get_recommendations_for_user(user_tower, user1, post_db, top_k=10)
    
    # Compare two users
    compare_two_users(user_tower, user1, user2, post_db)
    
    # Find similar posts
    target_post = {
        'category': 'tech',
        'post_category': np.array([0, 1, 0, 0, 0]),
        'post_engagement': 0.8,
        'post_recency': 0.9
    }
    find_similar_posts(post_tower, target_post, post_db, top_k=5)
    
    print("\n✅ Done!")

if __name__ == "__main__":
    main()