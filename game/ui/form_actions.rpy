init python:
    # Alterna un día en el selector del formulario (reasigna para refrescar)
    def toggle_new_rec_day(d):
        days = list(store.new_rec_days)
        if d in days:
            days.remove(d)
        else:
            days.append(d)
        store.new_rec_days = days

    def bump_new_rec_h(d):
        store.new_rec_h = (store.new_rec_h + d) % 24

    def bump_new_rec_m(d):
        store.new_rec_m = (store.new_rec_m + d) % 60

    # Carga el estado actual de la tarea en el editor de repetición.
    def open_edit_recurrence(index):
        if not 0 <= index < len(store.tasks):
            return
        task = store.tasks[index]
        rec = task.get("recurrence") or {}
        parts = quest_time_parts(quest_task_time(task))
        store.new_rec_freq = rec.get("freq", "ninguna")
        store.new_rec_days = list(rec.get("days", []))
        store.new_has_time = bool(parts)
        store.new_rec_h = parts[0] if parts else 8
        store.new_rec_m = parts[1] if parts else 0
        store.new_reminder = bool(task.get("reminder", False))
        renpy.show_screen("edit_recurrence_screen", i=index)
        renpy.restart_interaction()

    # Guarda solo la regla de la tarea: las copias ya creadas no se tocan.
    def save_task_recurrence_form(index):
        if not 0 <= index < len(store.tasks):
            renpy.hide_screen("edit_recurrence_screen")
            return
        if store.new_rec_freq in ("semanal", "mensual") and not store.new_rec_days:
            renpy.notify("Elige al menos un día para repetir.")
            return
        if store.new_rec_freq == "ninguna":
            # Una tarea que no repetía conserva su hora y su recordatorio.
            if store.tasks[index].get("recurrence"):
                set_recurrence(index, "ninguna", [], "", notify=False)
                renpy.notify("Repetición eliminada")
            renpy.hide_screen("edit_recurrence_screen")
            return
        time_txt = "%02d:%02d" % (store.new_rec_h, store.new_rec_m) if store.new_has_time else ""
        set_recurrence(index, store.new_rec_freq, store.new_rec_days, time_txt, notify=False)
        task = store.tasks[index]
        task["reminder"] = bool(store.new_has_time and store.new_reminder)
        save_quest_data()
        renpy.hide_screen("edit_recurrence_screen")
        if task["reminder"]:
            renpy.notify("Repetición guardada. " + quest_reminder_status())
        else:
            renpy.notify("Repetición guardada.")
