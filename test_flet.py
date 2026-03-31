import flet as ft
def main(page):
    try:
        page.window_width = 800
        print("window_width OK")
    except Exception as e:
        print("window_width ERROR", e)
    
    try:
        page.open(ft.SnackBar(ft.Text('H')))
        print("page.open OK")
    except Exception as e:
        print("page.open ERROR", e)
    
    try:
        page.snack_bar = ft.SnackBar(ft.Text('H'))
        page.snack_bar.open = True
        page.update()
        print("snack_bar OK")
    except Exception as e:
        print("snack_bar ERROR", e)

    try:
        page.window.close()
    except:
        pass
    
    try:
        page.window_close()
    except:
        pass

ft.app(main)
