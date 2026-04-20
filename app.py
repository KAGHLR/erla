from flask import Flask, render_template, request, session
import math

app = Flask(__name__)
app.secret_key = 'super_secret_key_change_me'

def calculate_erlang_b(intensity, target_prob):
    """
    Устойчивый алгоритм расчёта с использованием рекуррентной формулы.
    Работает с большими числами без переполнения.
    """
    a = float(intensity)
    r = float(target_prob)
    
    # Рекуррентная формула Эрланга B:
    # B(0) = 1
    # B(i) = (a * B(i-1)) / (i + a * B(i-1))
    
    b = 1.0  # B(0) = 1
    i = 1
    
    while b > r:
        b = (a * b) / (i + a * b)
        i += 1
        
        # Защита от бесконечного цикла
        if i > 10000:
            raise ValueError("Не удалось найти решение. Проверьте входные данные.")
    
    return i - 1, b

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    
    if request.method == 'POST':
        try:
            r = float(request.form['blocking_prob'])
            a = float(request.form['intensity'])
            
            session['blocking_prob'] = r
            session['intensity'] = a
            
            channels, actual_pb = calculate_erlang_b(a, r)
            
            result = {
                'intensity': a,
                'blocking_prob': r,
                'channels': channels,
                'actual_pb': actual_pb,
                'success': True
            }
            
        except ValueError as e:
            result = {
                'error': str(e),
                'success': False
            }
        except Exception as e:
            result = {
                'error': f'Ошибка вычисления: {str(e)}',
                'success': False
            }
    
    return render_template('index.html', result=result)

@app.route('/clear')
def clear():
    session.clear()
    return render_template('index.html', result=None)

if __name__ == '__main__':
    app.run(debug=True)
