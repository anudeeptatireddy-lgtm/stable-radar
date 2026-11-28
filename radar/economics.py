from __future__ import annotations
import numpy as np
from radar import config

def unit(econ=None):
    e = econ or config.economics()
    f, r = e["funnel"], e["revenue"]
    conv = f["view_to_click"] * f["click_to_install"] * f["install_to_kyc"] * f["kyc_to_funded"]
    rev_funded = r["avg_first_deposit_inr"] * r["take_rate_first_year"] * r["repeat_multiplier"]
    return conv, rev_funded, conv * rev_funded  # conv per view, revenue/funded, revenue/view

def price(views, econ=None):
    """views: list of recent reel views (most recent 12 used). Returns dict of rupee metrics."""
    e = econ or config.economics()
    fm = e["fee_model"]
    conv, rev_funded, rev_view = unit(e)
    v = np.asarray(views, float)[:12]
    med = float(np.median(v))
    fee = min(max(fm["cpm_inr"] * med / 1000.0, fm["min_fee_inr"]), fm["max_fee_inr"])
    v_be = fee / rev_view
    exp_funded = med * conv
    cpfi = fee / exp_funded if exp_funded > 0 else float("inf")
    all_v = np.asarray(views, float)
    p_be = (float((all_v >= v_be).sum()) + 1) / (len(all_v) + 2)  # Laplace
    return dict(fee_est=fee, v_breakeven=v_be, expected_views=med, expected_funded=exp_funded,
                cpfi_expected=cpfi, p_breakeven=p_be, revenue_per_funded=rev_funded)

def portfolio(B, s, k, hours_per_week, hourly_cost, p_incident, incident_cost):
    return dict(annual_saving=12 * B * s * (1 - 1 / k),
                hours_saved_value=hours_per_week * 52 * hourly_cost * 0.8,
                risk_avoided_scenario=p_incident * incident_cost)
