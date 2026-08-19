"""
Product Eligibility and Ownership Validation Module.
Cogni NPN Project — Step 9A Execution
"""

import os
import pandas as pd
import yaml


def check_product_eligibility(raw_age, raw_income, raw_credit_score, raw_balance, catalog_info):
    """
    Validates customer eligibility against catalog constraints using raw business-unit values.
    """
    eligible = True
    reasons = []
    
    min_age = catalog_info.get('min_age', 18)
    max_age = catalog_info.get('max_age', 100)
    min_inc = catalog_info.get('min_income', 0)
    min_cs = catalog_info.get('min_credit_score', 0)
    min_bal = catalog_info.get('min_balance', 0)
    
    if raw_age < min_age or raw_age > max_age:
        eligible = False
        reasons.append(f"age_out_of_range (customer_age={raw_age}, allowed=[{min_age}, {max_age}])")
        
    if raw_income < min_inc:
        eligible = False
        reasons.append(f"income_below_minimum (customer_income={raw_income}, required={min_inc})")
        
    if raw_credit_score < min_cs:
        eligible = False
        reasons.append(f"credit_score_below_minimum (customer_credit_score={raw_credit_score}, required={min_cs})")
        
    if raw_balance < min_bal:
        eligible = False
        reasons.append(f"balance_below_minimum (customer_balance={raw_balance}, required={min_bal})")
        
    return eligible, reasons


def check_product_ownership(customer_row, product_id, ownership_config):
    """
    Checks product ownership using raw 0/1 ownership flags from the eligibility profile.

    The scoring dataset contains standardized ownership columns, which must never be
    used for this decision. Raw profile fields are made available with a ``raw_``
    prefix (for example, ``raw_has_credit_card``).
    """
    if product_id not in ownership_config:
        return False

    p_config = ownership_config[product_id]
    if not p_config.get('ownership_enforceable', True):
        return False

    fields = p_config.get('ownership_fields', [])
    if not fields:
        return False

    raw_values = [customer_row.get(f'raw_{field}', 0) for field in fields]
    if p_config.get('ownership_logic', 'any') != 'any':
        raise ValueError(f"Unsupported ownership logic for {product_id}")
    return any(value == 1 for value in raw_values)
