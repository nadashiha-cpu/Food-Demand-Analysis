import argparse
from pathlib import Path
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument('data_dir', type=Path)
args = parser.parse_args()
read = lambda name: pd.read_csv(args.data_dir / f'{name}.csv')
train = read('train')
merged = train.copy()
for name, key in [('meal_info','meal_id'), ('fulfilment_center_info','center_id')]:
    merged = merged.merge(read(name), on=key, how='left', validate='many_to_one', indicator=True)
    if not merged['_merge'].eq('both').all():
        raise ValueError(f'Unmatched keys: {name}')
    merged = merged.drop(columns='_merge')
    if len(merged) != len(train) or merged.num_orders.sum() != train.num_orders.sum():
        raise ValueError(f'Row count or order total changed: {name}')
    print(name, len(merged), merged.num_orders.sum())
print('Missing values:', merged.isna().sum().sum())
print('Duplicate grain:', merged.duplicated(['week','center_id','meal_id']).sum())
print('Checkout above base:', merged.checkout_price.gt(merged.base_price).sum())
