from stockroom.export.sheet import sheet


def test_one_line_per_row():
    assert sheet([{"supplier": "Berg", "item": "plums", "units": 4}]) == "supplier,item,units\r\nBerg,plums,4\r\n"
