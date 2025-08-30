import cv2
import pytesseract
import pyttsx3
import serial
import time
from PIL import Image

engine = pyttsx3.init()


ser = serial.Serial('COM3', 9600, timeout=1)
time.sleep(2)  
print("Serial connection established with ESP32.")

def perform_ocr_and_tts(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    pil_image = Image.fromarray(gray)
    
    text = pytesseract.image_to_string(pil_image)
    
    if text.strip():
        print(f"Extracted Text: {text}")
    
        engine.say(text)
        engine.runAndWait()
        
        ser.write(b'1')
        time.sleep(2)  
        ser.write(b'0') 
        print("Physical LED controlled: ON (Success)")
    else:
        print("No text detected in the image.")

cap = cv2.VideoCapture(0)
last_trigger_time = 0
trigger_delay = 5  
ldr_threshold = 500  

print("Smart Reader project started. Waiting for light change...")
print("Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read frame from webcam.")
        break
    
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').strip()
        if line:
            try:
                ldr_value = int(line)
                current_time = time.time()
                
                if ldr_value < ldr_threshold and (current_time - last_trigger_time > trigger_delay):
                    print(f"Light level dropped ({ldr_value}). Capturing image...")
                    perform_ocr_and_tts(frame)
                    last_trigger_time = current_time
            except ValueError:
                pass 
   
    cv2.imshow("Smart Reader - Live Feed", frame)
   
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
ser.close()
