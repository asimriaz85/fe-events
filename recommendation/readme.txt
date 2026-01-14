# Install dependencies
pip install tensorflow numpy scikit-learn

# Run the script
python two_tower_recommendation.py
```

---

## What the Script Does:

### **1. Training (Lines 1-200)**
- Generates 10,000 dummy user-post interactions
- Splits into 80% train, 20% test
- Trains two-tower model for 10 epochs
- Evaluates on test set
- Saves models to disk

### **2. Embedding Generation (Lines 200-250)**
- Creates 100 dummy posts
- Generates embeddings for each post
- Saves to `post_embeddings.pkl`

### **3. Querying (Lines 250-350)**
- **Get recommendations**: Given user profile, rank all posts by similarity
- **Compare users**: Show how different users get different recommendations
- **Find similar posts**: Given a post, find similar posts

---

## Example Output:
```
Training model...
Epoch 1/10
32/32 [==============================] - 2s 45ms/step - loss: 0.6234 - accuracy: 0.6543 - auc: 0.7012
...
Epoch 10/10
32/32 [==============================] - 1s 32ms/step - loss: 0.4521 - accuracy: 0.7834 - auc: 0.8523

Test Results:
  Loss: 0.4423
  Accuracy: 0.7912
  AUC: 0.8601

Generating embeddings for 100 posts...

==================================================
GETTING RECOMMENDATIONS
==================================================

User Profile:
  Age: 28
  Interests: ['food', 'travel']

Top 10 Recommendations:
--------------------------------------------------
1. Post #42 | Category: food     | Score: 0.8234
2. Post #78 | Category: travel   | Score: 0.8103
3. Post #12 | Category: food     | Score: 0.7856
4. Post #91 | Category: travel   | Score: 0.7654
5. Post #33 | Category: food     | Score: 0.7432
...