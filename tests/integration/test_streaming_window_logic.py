from processing.flink.window_aggregation import floor_ts


def test_floor_ts():
    assert floor_ts(101.0, 30) == 90.0
    assert floor_ts(60.0, 30) == 60.0
