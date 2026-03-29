import pandas as pd
import json

# This script reads the JSON file containing products and their reviews, flattens the data, and saves it into a CSV file.

with open("##path to the json file##", 'r', encoding='utf-8') as f:
    data = json.load(f)

raw_da = np.array([])
for product in data:
    for rev in product['reviews']:
        produit = product.get('title')
        link = product.get('link')
        username = rev['username']
        rating = rev['rating']
        comment = rev['comment']
        item = rev['item']
        date = rev['date']
        # raw_da.append()
        raw_da = np.append(raw_da, [produit, link, username, rating, comment, item, date])
raw_da = raw_da.reshape(-1, 7)
df = pd.DataFrame(raw_da, columns=['Product', 'Link', 'Username', 'Rating', 'Comment', 'Item', 'Date'])
# df['Rating'] = df['Rating'].str[7:]
# df['Item'] = df['Item'].str[6:]

df.to_csv("##Specify the path where you want the file to be saved##", index=False)