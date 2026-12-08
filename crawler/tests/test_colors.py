import pytest

from crawler.colors import OTHER_COLORS, split_color


@pytest.mark.parametrize("text,expected", [
    ("1.8G (Màu khác)", ("1.8G", OTHER_COLORS)),
    ("1.8G (Trắng ngọc trai)", ("1.8G", "Trắng ngọc trai")),
    ("G ( Đỏ cá tính, Trắng ngọc quý phái )", ("G", "Đỏ cá tính, Trắng ngọc quý phái")),
    ("CVT Top Trắng ngọc trai", ("CVT Top", "Trắng ngọc trai")),
    ("CVT các màu khác", ("CVT", OTHER_COLORS)),
    ("Hybrid Trắng ngọc trai/ Đen, Ngọc lam/ Đen , Cam/ Đen", ("Hybrid", "Trắng ngọc trai/Đen, Ngọc lam/Đen, Cam/Đen")),
    ("Legender 2.4AT 4x2 (2 tông màu)", ("Legender 2.4AT 4x2", "2 tông màu")),
    ("Đỏ, đen", ("", "Đỏ, đen")),
    ("màu bạc", ("", "Bạc")),
    ("1 tông màu", ("", "1 tông màu")),
    ("Hybrid 1 tông màu", ("Hybrid", "1 tông màu")),
    ("Territory Platinum 1.5AT Màu Xanh", ("Territory Platinum 1.5AT", "Xanh")),
])
def test_split_color(text, expected):
    assert split_color(text) == expected


@pytest.mark.parametrize("text", ["2.4 AT 4x2", "Cửa sổ trời đơn", "Eco", "Plus (Pin)", "N Line", "e:HEV RS"])
def test_no_color(text):
    assert split_color(text) == (text, None)
