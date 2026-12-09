# Pantallas de aviso de la Fase 5. Imagen dedicada si el usuario la coloca
# en images/comandante/; en su defecto, la mascota del tema activo.

init python:
    def quest_startup_picture(custom, pose):
        # Imagen dedicada si existe; si no, la mascota del tema activo.
        if renpy.loadable(custom):
            return custom
        return guide_image(pose)

    def quest_startup_count_text(count):
        # Singular y plural escritos a mano: el juego se lee en voz alta.
        # Sin reproche: solo el dato, porque el aviso no debe dar ansiedad.
        if count == 1:
            return _("Tienes 1 tarea de días anteriores.")
        return _("Tienes %d tareas de días anteriores.") % count

    def quest_startup_today_text(count):
        if count == 1:
            return _("Hoy tienes 1 tarea por completar.")
        return _("Hoy tienes %d tareas por completar.") % count

screen quest_startup_overdue(count=0):
    modal True
    zorder 190
    add Solid("#0E131055")
    frame:
        xalign 0.5 yalign 0.5 xsize 900 padding (40, 36)
        background get_theme_panel()
        vbox:
            spacing 26
            xalign 0.5
            add quest_startup_picture("images/comandante/tareas_atrasadas.png", "pose_serious"):
                xysize (420, 420)
                fit "contain"
                xalign 0.5
            text quest_startup_count_text(count):
                style "todo_text"
                size 42
                color "#FFFFFF"
                substitute False
                textalign 0.5
            text (_("%s quiere que logres tus tareas. Hoy damos el primer paso.") % quest_guide_name()):
                size 30
                color "#D5EEE4"
                textalign 0.5
            hbox:
                spacing 22
                xalign 0.5
                textbutton _("Ver tareas") style "todo_button_small" text_style "todo_button_small_text" action [Function(quest_startup_close_all), SetVariable("task_filter", "all"), Function(quest_navigate)]
                textbutton _("Ahora no") style "todo_button_small" text_style "todo_button_small_text" action Hide("quest_startup_overdue")

screen quest_startup_due_today(count=0):
    modal True
    zorder 190
    add Solid("#0E131055")
    frame:
        xalign 0.5 yalign 0.5 xsize 900 padding (40, 36)
        background get_theme_panel()
        vbox:
            spacing 26
            xalign 0.5
            add quest_startup_picture("images/comandante/tareas_hoy.png", "pose_greeting"):
                xysize (420, 420)
                fit "contain"
                xalign 0.5
            text quest_startup_today_text(count):
                style "todo_text"
                size 42
                color "#FFFFFF"
                substitute False
                textalign 0.5
            text _("Un paso pequeño es suficiente para empezar."):
                size 30
                color "#D5EEE4"
                textalign 0.5
            hbox:
                spacing 22
                xalign 0.5
                textbutton _("Ver tareas") style "todo_button_small" text_style "todo_button_small_text" action [Function(quest_startup_close_all), SetVariable("task_filter", "today"), Function(quest_navigate)]
                textbutton _("Ahora no") style "todo_button_small" text_style "todo_button_small_text" action Hide("quest_startup_due_today")
