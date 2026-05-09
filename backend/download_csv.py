import gdown, os
os.makedirs('data', exist_ok=True)
file_id = '1iyi7la_SIn5xFxYxH6wr32sX3ErlUKh8'
gdown.download(id=file_id, output='data/un_voting_data.csv', quiet=False)
size = os.path.getsize('data/un_voting_data.csv') / 1024 / 1024
print(f'Done: {size:.1f} MB')
