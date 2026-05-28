from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import os
import pandas as pd

load_dotenv('/home/ernest/mpwatch-updated-analysis/.env')

def get_engine():
    return create_engine(os.getenv("DB_URL"))

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]


def chunks_ret(lst, n):
    ret_lst = []
    for i in range(0, len(lst), n):
        ret_lst.append(lst[i:i+n])
    return ret_lst


def stringify_for_sql(param_list, param_decorator=""):
    return ",".join(
        f"{param_decorator}{param}{param_decorator}" for param in param_list
    )

def get_ads_from_image_ids(
    con,
    image_ids,
    image_chunk_size=256,
    ad_chunk_size=128
):
    image_ad_dfs = []

    # -----------------------------------
    # chunk image_ids lookup first
    # -----------------------------------
    for image_id_chunk in chunks(list(image_ids), image_chunk_size):

        q_ad_ids = text(
            f"""
            select image_id, ad_id
            from tbl_image_ref
            where image_id in ({stringify_for_sql(image_id_chunk)})
            """
        )

        image_ad_df_chunk = pd.read_sql(q_ad_ids, con)

        image_ad_dfs.append(image_ad_df_chunk)

    # combine all image -> ad mappings
    image_ad_df = pd.concat(image_ad_dfs, ignore_index=True)

    # dedupe ads early
    ad_ids = image_ad_df['ad_id'].drop_duplicates().tolist()

    dfs = []

    # -----------------------------------
    # chunk ad lookups
    # -----------------------------------
    for ad_id_chunk in chunks(ad_ids, ad_chunk_size):

        q = text(
            f"""
            select
                ta.id as ad_id,
                ta.date_posted,
                ta.date_created,
                tc.id as city_id,
                tc."name" as city_name,
                tc.xcoord,
                tc.ycoord,
                ts.id as state_id,
                ts.description as state_name,
                ts.code as state_code,
                tpd.phone_id,
                tpd.phone
            from tbl_ad ta
            join tbl_city tc on tc.id = ta.city_id
            join tbl_state ts on ts.id = ta.state_id
            join tbl_phone_detail tpd on tpd.ad_id = ta.id
            where ta.country_id = 2
              and ta.id in ({stringify_for_sql(ad_id_chunk)})
            """
        )

        df = pd.read_sql(q, con)

        # ensure date columns are proper datetimes
        date_cols = ['date_posted', 'date_created']

        for col in date_cols:
            df[col] = pd.to_datetime(df[col], errors='coerce')

        dfs.append(df)

    if len(dfs) == 0:
        return pd.DataFrame()

    return pd.concat(dfs, ignore_index=True)