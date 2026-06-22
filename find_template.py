import time
import json
import cv2
import numpy as np
import mss


def get_trigger():
    with open('config.json', 'r') as file:
        config = json.load(file)
    return float(config.get('TRIGGER', 0.75))


def get_status():
    with open('config.json', 'r') as file:
        config = json.load(file)
    return bool(config.get('STATUS', 0))


def get_time():
    with open('config.json', 'r') as file:
        config = json.load(file)
    return bool(config.get('TIME', 0.5))


def check_templates(img = None):
    template = cv2.imread('template.png')
    if (img is None or template is None):
        return None
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    scales = np.arange(0.5, 1.55, 0.05)
    best_match = {
        'location' : None,
        'confidence' : -1,
        'width' : 0,
        'height' : 0
    }
    height, width = template_gray.shape
    for scale in scales:
        new_height = int(height * scale)
        new_width = int(width * scale)
        if (new_height < 10 or new_width < 10): #Пропускаем маленький шаблоны
            continue
        if (new_height > img_gray.shape[0] or new_width > img_gray.shape[1]): #Пропускаем большие шаблоны
            continue
        scaled_template = cv2.resize(template_gray, (new_width, new_height), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
        result = cv2.matchTemplate(img_gray, scaled_template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        confidence = max_val
        location = max_loc
        if confidence > best_match['confidence']:
            best_match['location'] = location
            best_match['confidence'] = confidence
            best_match['height'] = new_height
            best_match['width'] = new_width
    return best_match


def get_best_match():
    while get_status() == True:
        with mss.MSS() as sct:
            screenchot = sct.grab(sct.monitors[0])
            img = np.array(screenchot)
        best_match = check_templates(img=img)
        trigger = get_trigger() #Обновляем потому что могли изменить
        if (best_match is None):
            return 'Ошибка загрузки изображения'
        if best_match['confidence'] >= trigger:
            return best_match
        waiting_time = get_time()
        time.sleep(waiting_time)
    return None #Вернет None только если его выключили через кнопку

