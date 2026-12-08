screen deadline_pick_screen(i, j=None):
    modal True
    zorder 150

    add get_theme_bg()

    key "game_menu" action Hide("deadline_pick_screen")
    text "Elige una fecha" style "todo_title" size 54 xalign 0.5 ypos 50
    textbutton "Volver" style "todo_button_small" text_style "todo_button_small_text" xpos 30 ypos 140 action Hide("deadline_pick_screen")

    $ cy = pick_year if pick_year else today_tuple()[0]
    $ cm = pick_month if pick_month else today_tuple()[1]
    $ grid = month_grid(cy, cm)

    text "[MONTHS_ES[cm-1]] [cy]" style "todo_text" size 42 bold True xalign 0.5 ypos 270

    hbox:
        xalign 0.5
        ypos 350
        spacing 30

        textbutton "◀" action Function(month_move, -1) style "todo_button_nav" text_style "todo_button_nav_text"
        textbutton "Hoy" action Function(set_pick_today) style "todo_button_nav" text_style "todo_button_nav_text"
        textbutton "▶" action Function(month_move, 1) style "todo_button_nav" text_style "todo_button_nav_text"

    grid 7 1:
        xalign 0.5
        ypos 460
        xspacing 8

        for wd in WEEKDAYS_ES:
            fixed:
                xsize 120
                ysize 50
                text wd style "todo_text" size 34 xalign 0.5 yalign 0.5

    vbox:
        xalign 0.5
        ypos 530
        spacing 8

        for week in grid:
            grid 7 1:
                xalign 0.5
                xspacing 8

                for d in week:
                    $ dkey = (d.year, d.month, d.day)
                    $ in_month = d.month == cm
                    $ is_today = dkey == today_tuple()
                    $ has_dl = count_deadlines_on(dkey) > 0
                    $ d_action = Function(set_subtask_deadline, i, j, dkey) if j is not None else Function(set_deadline, i, dkey)

                    frame:
                        background (Solid("#FFD54F") if is_today else None)
                        padding (3, 3)
                        textbutton str(d.day):
                            action [d_action, Hide("deadline_pick_screen")]
                            background get_theme_button("selected" if has_dl else "idle")
                            style "cal_day"
                            text_style "cal_day_text"
                            text_color ("#212121" if in_month else "#526C76")
                            text_bold is_today
                            xsize (114 if is_today else 120)
                            ysize (94 if is_today else 100)

    $ clear_dl_action = [Function(set_subtask_deadline, i, j, None) if j is not None else Function(set_deadline, i, None), Hide("deadline_pick_screen")]

    textbutton "Quitar fecha" action clear_dl_action style "todo_button" text_style "todo_button_text":
        xalign 0.5
        ypos 1250


################################################################################
## Pantalla: Calendario
################################################################################

screen calendar_screen():
    modal True

    add get_theme_bg()

    key "game_menu" action Function(quest_navigate)
    use quest_header("Mi calendario")

    $ cy = pick_year if pick_year else today_tuple()[0]
    $ cm = pick_month if pick_month else today_tuple()[1]
    $ grid = month_grid(cy, cm)
    $ sel = cal_selected if valid_date(cal_selected) else today_tuple()

    text "[MONTHS_ES[cm-1]] [cy]" style "todo_text" size 42 bold True xalign 0.5 ypos 270

    hbox:
        xalign 0.5
        ypos 350
        spacing 30

        textbutton "◀" action Function(month_move, -1) style "todo_button_nav" text_style "todo_button_nav_text"
        textbutton "Hoy" action Function(set_pick_today) style "todo_button_nav" text_style "todo_button_nav_text"
        textbutton "▶" action Function(month_move, 1) style "todo_button_nav" text_style "todo_button_nav_text"

    grid 7 1:
        xalign 0.5
        ypos 460
        xspacing 8

        for wd in WEEKDAYS_ES:
            fixed:
                xsize 120
                ysize 50
                text wd style "todo_text" size 34 xalign 0.5 yalign 0.01

    vbox:
        xalign 0.5
        ypos 530
        spacing 7

        for week in grid:
            grid 7 1:
                xalign 0.5
                xspacing 8

                for d in week:
                    $ dkey = (d.year, d.month, d.day)
                    $ in_month = d.month == cm
                    $ is_today = dkey == today_tuple()
                    $ is_sel = dkey == sel
                    $ n_dl = len(calendar_entries(dkey))
                    $ dlabel = ("%d" % d.day) + (("  ·%d" % n_dl) if n_dl else "")

                    # El anillo ámbar marca "hoy" aunque el día esté seleccionado
                    # o tenga tareas: la selección conserva su propio relleno.
                    frame:
                        background (Solid("#FFD54F") if is_today else None)
                        padding (3, 3)
                        textbutton dlabel:
                            action SetVariable("cal_selected", dkey)
                            background get_theme_button("selected" if is_sel else "idle")
                            style "cal_day"
                            text_style "cal_day_text"
                            text_color ("#212121" if in_month else "#526C76")
                            text_bold is_today
                            xsize (114 if is_today else 120)
                            ysize (94 if is_today else 100)

    $ sel_tasks = calendar_entries(sel)
    # El total repetido aquí permite comparar de un vistazo con el globo del día.
    $ sel_title = "Tareas del %d de %s · %d" % (sel[2], MONTHS_ES[sel[1] - 1], len(sel_tasks))

    text "[sel_title]" style "todo_text" size 36 xalign 0.5 ypos 1210

    if not sel_tasks:
        text "No hay tareas para este día." style "todo_text" xalign 0.5 ypos 1280
    else:
        viewport:
            xalign 0.5
            ypos 1280
            xsize 900
            ysize 420
            scrollbars "vertical"
            mousewheel True
            draggable True

            vbox:
                spacing 18
                xalign 0.5

                for idx, j, stext in sel_tasks:
                    $ t = tasks[idx]
                    $ c_status = "#A5D6A7" if t["done"] else "#FFFFFF"
                    $ dlabel2 = t["title"] + ((" - " + stext) if stext else "")

                    frame:
                        background Solid("#FFFFFF22")
                        padding (20, 16)
                        xminimum 850

                        hbox:
                            spacing 15
                            text "[dlabel2]" style "task_item" color c_status xmaximum 400
                            text "· [t.get('list', task_lists[0]).capitalize()]" style "task_item" size 30 color "#B9F6CA" xmaximum 180
                            textbutton "Abrir" action Show("task_detail_screen", i=idx):
                                style "todo_button_small"
                                text_style "todo_button_small_text"
