#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import httpagentparser
import numpy as np


# In[2]:


# imp_df_06 = pd.read_csv('ipinyou/make-ipinyou-data/original-data/ipinyou.contest.dataset/training2nd/imp.20130608.txt.bz2', sep="\t", header=None, compression='bz2')
# clk_df_06 = pd.read_csv('ipinyou/make-ipinyou-data/original-data/ipinyou.contest.dataset/training2nd/clk.20130606.txt.bz2', sep="\t", header=None, compression='bz2')


# In[3]:


# imp_clk_df_06 = imp_df_06.copy()
# imp_clk_df_06['click'] = imp_clk_df_06[0].isin(clk_df_06[0]).astype(int)


# In[4]:


import pandas as pd
from pathlib import Path

# Set base path to the dataset
base_path = Path('ipinyou/make-ipinyou-data/original-data/ipinyou.contest.dataset/training2nd')

# Initialize empty list to hold daily DataFrames
combined_dfs = []

# Process each day
for day in range(7, 13):  # June 7 to 12 inclusive
    date = f'201306{day:02d}'
    
    # Load impression and click files
    imp_file = base_path / f'imp.{date}.txt.bz2'
    clk_file = base_path / f'clk.{date}.txt.bz2'
    
    imp_df = pd.read_csv(imp_file, sep='\t', header=None, compression='bz2')
    clk_df = pd.read_csv(clk_file, sep='\t', header=None, compression='bz2')
    
    # Merge: mark clicks in impression logs
    imp_df['click'] = imp_df[0].isin(clk_df[0]).astype(int)
    
    # Add to list
    combined_dfs.append(imp_df)

imp_clk_df = pd.concat(combined_dfs, ignore_index=True)


# In[5]:


imp_clk_df_06 = imp_clk_df.copy()


# In[6]:


imp_clk_df_06.shape


# In[ ]:





# In[7]:


new_column_names = [
    "Bid_ID", "Timestamp", "Log_Type", "iPinYou_Id", "User_Agent", "IP",
    "Region_ID", "City_ID", "Ad_Exchange", "Domain", "URL",
    "Anonymous_URL", "Ad_Slot_ID", "Ad_Slot_Width", "Ad_Slot_Height",
    "Ad_Slot_Visibility", "Ad_Slot_Format", "Ad_Slot_Floor_Price",
    "Creative_ID", "Bidding_Price", "Paying_Price", "Landing_Page_URL",
    "Advertiser_ID", "User_Profile_IDs", "Click"
]

imp_clk_df_06.columns = new_column_names
imp_clk_df_06.columns


# In[ ]:





# # Timestamp

# In[8]:


imp_clk_df_06["Timestamp"] = imp_clk_df_06["Timestamp"].astype(str)


# In[9]:


dateandtime = pd.to_datetime(imp_clk_df_06["Timestamp"].str[:14], format='%Y%m%d%H%M%S')


# In[63]:


processed_df_06 = pd.DataFrame()
processed_df_06['hour'] = dateandtime.dt.hour
processed_df_06['minute'] = dateandtime.dt.minute
processed_df_06['day_of_the_week'] = dateandtime.dt.dayofweek
processed_df_06['is_weekend'] = dateandtime.dt.dayofweek.isin([5,6]).astype(int)


# In[11]:


processed_df_06['hour'].value_counts()


# In[12]:


def get_part_of_day(hour):
    if 5 <= hour < 12:
        return 'morning'
    elif 12 <= hour < 17:
        return 'afternoon'
    elif 17 <= hour < 21:
        return 'evening'
    else:
        return 'night'

processed_df_06['part_of_the_day'] = processed_df_06['hour'].apply(get_part_of_day)


# In[13]:


processed_df_06.head()


# # User Agent

# In[14]:


user_agents = imp_clk_df_06["User_Agent"].apply(httpagentparser.simple_detect)


# In[15]:


user_agents.head()


# In[16]:


user_agents_str = user_agents.astype(str)


split_user_agents = user_agents_str.str.strip("()").str.split(",", expand=True)

os_raw = split_user_agents[0].str.strip()
browser_raw = split_user_agents[1].str.strip()

# Step 4: Define the mapping functions
def get_os_family(os):
    os = os.lower()
    if 'windows' in os:
        return 'Windows'
    elif 'mac' in os:
        return 'Mac'
    elif 'linux' in os or 'ubuntu' in os:
        return 'Linux'
    elif 'android' in os:
        return 'Android'
    elif 'ios' in os:
        return 'iOS'
    else:
        return 'Other'

def get_browser_family(browser):
    browser = browser.lower()
    if 'chrome' in browser:
        return 'Chrome'
    elif 'safari' in browser:
        return 'Safari'
    elif 'firefox' in browser:
        return 'Firefox'
    elif 'msie' in browser or 'internet explorer' in browser or 'trident' in browser:
        return 'Internet Explorer'
    elif 'edge' in browser:
        return 'Edge'
    elif 'opera' in browser:
        return 'Opera'
    else:
        return 'Other'

# Step 5: Apply the mappings
processed_df_06['os_family'] = os_raw.apply(get_os_family)
processed_df_06['browser_family'] = browser_raw.apply(get_browser_family)


# In[17]:


def get_device_type(os):
    os = os.lower()
    if "windows" in os or "linux" in os or "mac" in os:
        return "desktop"
    elif "android" in os or "ios" in os:
        return "mobile"
    else:
        return "other"

processed_df_06['device_type'] = processed_df_06['os_family'].apply(get_device_type)


# In[18]:


processed_df_06['device_type'].value_counts()


# In[19]:


processed_df_06.columns


# # IP Address

# In[20]:


import hashlib

def hash_subnet(ip):
    # Split the IP by '.' and take the first 3 octets
    parts = ip.split('.')
    if len(parts) < 3:
        return None  # or a default value if invalid IP
    subnet = '.'.join(parts[:3])
    
    # Hash the subnet using MD5 and convert to an integer
    hash_object = hashlib.md5(subnet.encode())
    hashed = int(hash_object.hexdigest(), 16)
    
    # Optional: reduce the hash to a manageable size (e.g., 0 to 10^8)
    return hashed % (10**8)

# Apply this to your dataframe
processed_df_06['ip_subnet_hash'] = imp_clk_df_06['IP'].apply(hash_subnet)


# In[21]:


processed_df_06['ip_subnet_hash'].value_counts()


# In[22]:


processed_df_06['ip_subnet_hash'].value_counts()


# In[23]:


top_100_IPs = processed_df_06['ip_subnet_hash'].value_counts().nlargest(100).index

processed_df_06['ip_subnet_hash'] = processed_df_06['ip_subnet_hash'].where(processed_df_06['ip_subnet_hash'].isin(top_100_IPs), 'Other')


# In[24]:


processed_df_06.columns


# # Region, city, ad exchange

# In[25]:


imp_clk_df_06.columns


# In[26]:


processed_df_06["Region_ID"] = imp_clk_df_06["Region_ID"]
processed_df_06["City_ID"] = imp_clk_df_06["City_ID"]
processed_df_06["Ad_Exchange"] = imp_clk_df_06["Ad_Exchange"]


# # domain

# In[27]:


domain_counts = imp_clk_df_06["Domain"].value_counts()


# In[28]:


top_domains = domain_counts.nlargest(100).index


# In[29]:


processed_df_06['Domain_Cat'] = imp_clk_df_06['Domain'].apply(lambda x: x if x in top_domains else 'other')


# In[30]:


processed_df_06["Domain_Cat"].value_counts()


# # Ad Slot Id

# In[31]:


imp_clk_df_06["Ad_Slot_ID"].value_counts()


# In[32]:


top_100_slots = imp_clk_df_06['Ad_Slot_ID'].value_counts().nlargest(100).index

processed_df_06['Ad_Slot_ID_grouped'] = imp_clk_df_06['Ad_Slot_ID'].where(imp_clk_df_06['Ad_Slot_ID'].isin(top_100_slots), 'Other')


# In[33]:


processed_df_06["Ad_Slot_ID_grouped"].value_counts()


# In[34]:


processed_df_06.columns


# # Ad slot width and Height

# In[35]:


imp_clk_df_06.columns


# In[36]:


processed_df_06['ad_slot_width'] = imp_clk_df_06["Ad_Slot_Width"]
processed_df_06['ad_slot_height'] = imp_clk_df_06["Ad_Slot_Height"]


# In[37]:


imp_clk_df_06["Ad_Slot_Width"]


# In[38]:


processed_df_06['ad_slot_ratio'] = processed_df_06['ad_slot_width'] / processed_df_06['ad_slot_height']

processed_df_06['ad_slot_area'] = processed_df_06['ad_slot_width'] * processed_df_06['ad_slot_height']


# In[39]:


print(processed_df_06['ad_slot_ratio'].describe())
print(processed_df_06['ad_slot_area'].describe())


# In[40]:


imp_clk_df_06.columns


# # Ad slot visibility

# In[41]:


imp_clk_df_06["Ad_Slot_Visibility"].value_counts()


# In[42]:


processed_df_06["ad_slot_visibility"] = imp_clk_df_06["Ad_Slot_Visibility"]


# In[43]:


processed_df_06.columns


# # Ad slot format

# In[44]:


imp_clk_df_06["Ad_Slot_Format"].value_counts()


# In[45]:


processed_df_06["Ad_Slot_Format"] = imp_clk_df_06["Ad_Slot_Format"]


# In[46]:


processed_df_06.columns


# In[47]:


imp_clk_df_06.columns


# # Ad slot floor price

# In[48]:


processed_df_06["Ad_Slot_Floor_Price"] = imp_clk_df_06["Ad_Slot_Floor_Price"]


# In[49]:


processed_df_06.columns


# In[50]:


processed_df_06["Ad_Slot_Floor_Price"].describe()


# # Creative Id

# In[51]:


processed_df_06["Creative_ID"] = imp_clk_df_06["Creative_ID"]


# In[52]:


processed_df_06.shape


# In[53]:


imp_clk_df_06.columns


# # User Profile IDs

# In[54]:


imp_clk_df_06["User_Profile_IDs"]


# In[55]:


processed_df_06["User_Profile_IDs"] = imp_clk_df_06["User_Profile_IDs"]


# In[56]:


processed_df_06.columns


# # clicks

# In[57]:


processed_df_06["Click"] = imp_clk_df_06["Click"]


# In[58]:


processed_df_06.columns


# # Seperate by Advertiser Id

# In[59]:


processed_df_06["Advertiser_ID"] = imp_clk_df_06["Advertiser_ID"]


# In[66]:


processed_df_06.columns


# In[65]:


processed_df_06["Advertiser_ID"].value_counts()


# In[64]:


advertiser_ids = [1458, 3386, 3427, 3476, 3358]

for adv_id in advertiser_ids:
    # Filter the DataFrame for the current Advertiser_ID
    df_subset = processed_df_06[processed_df_06["Advertiser_ID"] == adv_id].copy()

    # Drop the Advertiser_ID column
    df_subset.drop(columns=["Advertiser_ID"], inplace=True)

    # Save to CSV
    df_subset.to_csv(f"processed_advertiser_{adv_id}.csv", index=False)

