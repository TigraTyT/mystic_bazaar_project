# курс магической валюты
GPC = 160.0  # 1 кристалл = 160 золотых gold to crystal


def convert_currency(units, direction='to_crystals'):
    if units is None or units < 0:
        return None
    if direction == 'to_crystals':
        return round(units / GPC, 2)
    elif direction == 'to_gold':
        return round(units * GPC, 2)
    else:
        return None
