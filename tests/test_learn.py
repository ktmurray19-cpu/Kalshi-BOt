import learn
from learn import Learned, fit, bucket_of


def rows(station, event, raw, used, mkt, h=20):
    return {"event": event, "station": station, "h": h, "raw": raw, "used": used, "mkt": mkt, "obs": None}


def test_bias_is_shrunk_and_signed():
    # NWS ran 2F cold on 5 days at KXXX: bias is +2 * 5 / (5 + prior 5) = +1.0
    rs = [rows("KXXX", f"E{i}", 50, 50, 50) for i in range(5)]
    actual = {f"E{i}": 52 for i in range(5)}
    out, _ = fit(rs, actual)
    assert out["bias"]["KXXX"] == 1.0


def test_bias_clamped():
    rs = [rows("KXXX", f"E{i}", 50, 50, 50) for i in range(200)]
    out, _ = fit(rs, {f"E{i}": 70 for i in range(200)})
    assert out["bias"]["KXXX"] == learn.MAX_BIAS


def test_model_weight_moves_toward_the_closer_forecaster():
    n = learn.MIN_DAYS_FOR_WEIGHT
    rs = [rows("K", f"E{i}", 50, 50, 54) for i in range(n)]       # model exact, market 4F off
    out, _ = fit(rs, {f"E{i}": 50 for i in range(n)})
    assert out["model_weight"] == learn.WEIGHT_RANGE[1]
    rs = [rows("K", f"E{i}", 54, 54, 50) for i in range(n)]       # market exact, model 4F off
    out, _ = fit(rs, {f"E{i}": 50 for i in range(n)})
    assert out["model_weight"] == learn.WEIGHT_RANGE[0]


def test_weight_needs_enough_days():
    rs = [rows("K", "E0", 50, 50, 54)]
    out, _ = fit(rs, {"E0": 50})
    assert out["model_weight"] == learn.config.MODEL_WEIGHT


def test_defaults_without_data():
    L = Learned()
    assert L.bias("KNYC") == 0.0
    from model import sigma_for
    assert L.sigma(10) == sigma_for(10)


def test_sigma_scale_applies_and_is_clamped():
    L = Learned({"sigma": {str(bucket_of(20)): 2.0}})
    from model import sigma_for
    assert L.sigma(20) == min(sigma_for(20) * 2.0, learn.config.SIGMA_MAX)
