# Puente opcional: las tareas siguen funcionando en PC o sin permisos Android.
default new_has_time = False
default new_reminder = False
default reminder_error = ""
default reminder_step = ""
default reminder_form_error = ""

init -1 python:
    def quest_time_parts(value):
        try:
            hour, minute = map(int, value.split(":"))
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                return hour, minute
        except (AttributeError, ValueError, TypeError):
            pass
        return None

    def quest_task_time(task):
        return task.get("time", (task.get("recurrence") or {}).get("time", ""))

    def quest_reminder_payload():
        result = []
        for task in store.tasks:
            parts = quest_time_parts(quest_task_time(task))
            if task.get("done") or not task.get("reminder") or not parts:
                continue
            # Una copia reabierta no duplica la serie que ya continúa en su hija.
            recurrence = task.get("recurrence") or {}
            if recurrence and task.get("next_task_id"):
                continue
            date = task.get("deadline")
            if not recurrence and not valid_date(date):
                continue
            result.append({"id": task["id"], "title": task["title"],
                "hour": parts[0], "minute": parts[1],
                "start": "%04d-%02d-%02d" % tuple(date) if valid_date(date) else "",
                "freq": recurrence.get("freq", ""), "days": recurrence.get("days", [])})
        return result

    def quest_native_reminders():
        from jnius import autoclass
        return (autoclass("com.dailyquest.reminders.Reminders"),
            autoclass("org.renpy.android.PythonSDLActivity").mActivity)

    def quest_reminder_reason(error):
        # C-min: la pantalla dice de qué tipo es la falla; el detalle completo
        # sigue yendo al log, que es donde se puede leer con calma.
        name = error.__class__.__name__
        if name == "AttributeError":
            return "sin puente nativo"
        if "Permission" in name:
            return "sin permiso"
        if "Java" in name:
            return "error de Android"
        return name

    # Opcion C: el paso que fallo se nombra junto a la causa. Cada llamada al
    # puente guarda su paso antes de ejecutarlo; si algo truena, la pantalla
    # de Opciones muestra paso y causa sin abrir el log.
    QUEST_REMINDER_STEP_LABELS = {
        "puente": "puente nativo",
        "tema": "tema del aviso",
        "sincronizar": "sincronización",
        "reprogramar": "reprogramación",
    }

    def quest_reminder_step_label(step):
        return QUEST_REMINDER_STEP_LABELS.get(step, step or "puente nativo")

    def quest_reminder_error_text(error, step="puente"):
        return ("No se pudieron programar los avisos (%s · %s). "
            "Revisa la instalación de Android.") % (
                quest_reminder_step_label(step), quest_reminder_reason(error))

    def quest_sync_reminders(force=False):
        if not renpy.android:
            return
        step = "puente"
        try:
            bridge, activity = quest_native_reminders()
            step = "tema"
            bridge.setTheme(activity, QUEST_THEME_ART[quest_theme_key()]["folder"])
            payload = _quest_json.dumps(quest_reminder_payload(), ensure_ascii=False)
            step = "sincronizar"
            bridge.sync(activity, payload)
            if force:
                # Al abrir tras "Forzar detención", Android ya canceló las alarmas.
                step = "reprogramar"
                bridge.reschedule(activity)
            store.reminder_error = ""
            store.reminder_step = ""
        except Exception as error:
            store.reminder_step = step
            store.reminder_error = quest_reminder_error_text(error, step)
            renpy.log("DailyQuest reminders [%s]: %s" % (step, error))

    def quest_reminder_status():
        if not renpy.android:
            return "Los avisos del teléfono funcionan al instalar el juego en Android."
        if store.reminder_error:
            return store.reminder_error
        try:
            bridge, activity = quest_native_reminders()
            if not bridge.allowed(activity):
                return "Los avisos están bloqueados. Activa el permiso de notificaciones."
            if not bridge.exact(activity):
                return "Avisos aproximados: Android puede retrasarlos."
            return "Avisos puntuales permitidos por Android."
        except Exception as error:
            return "Esta instalación no incluye los avisos de Android (%s)." % quest_reminder_reason(error)

    def quest_reminder_permission():
        if not renpy.android:
            return
        try:
            from jnius import autoclass
            bridge, activity = quest_native_reminders()
            bridge.channel(activity)
            if autoclass("android.os.Build$VERSION").SDK_INT >= 33 and not renpy.check_permission("android.permission.POST_NOTIFICATIONS"):
                renpy.request_permission("android.permission.POST_NOTIFICATIONS")
            else:
                bridge.notificationSettings(activity)
        except Exception as error:
            renpy.log("DailyQuest reminder permission: %s" % error)
            renpy.notify("No se pudo abrir el permiso de avisos.")

    def quest_exact_permission():
        try:
            bridge, activity = quest_native_reminders()
            bridge.exactSettings(activity)
        except Exception as error:
            renpy.log("DailyQuest exact permission: %s" % error)
            renpy.notify("No se pudo abrir la configuración de horarios.")

    def quest_poll_reminders():
        # El temporizador solo se instala en Android. También detecta permisos al volver.
        if not renpy.android:
            return
        try:
            bridge, activity = quest_native_reminders()
            state = (bool(bridge.allowed(activity)), bool(bridge.exact(activity)))
            if getattr(quest_poll_reminders, "last_state", None) != state:
                quest_sync_reminders()
                quest_poll_reminders.last_state = state
                renpy.restart_interaction()
            task_id = bridge.consumeTask(activity)
            if task_id:
                for i, task in enumerate(store.tasks):
                    if task["id"] == task_id:
                        store.current_list = task["list"]
                        quest_navigate()
                        renpy.show_screen("task_detail_screen", i=i)
                        renpy.restart_interaction()
                        break
        except Exception:
            pass

    def save_task_reminder(index, has_time, hour, minute, enabled):
        store.reminder_form_error = ""
        if not 0 <= index < len(store.tasks):
            store.reminder_form_error = "La tarea ya no está disponible. Cierra esta pantalla y vuelve a abrirla."
            return
        task = store.tasks[index]
        if enabled and (not has_time or (not task.get("recurrence") and not valid_date(task.get("deadline")))):
            store.reminder_form_error = "Falta una fecha para esta tarea. Elige Fecha del aviso aquí; la fecha de un paso no programa el aviso de la tarea."
            renpy.notify(store.reminder_form_error)
            return
        task["time"] = "%02d:%02d" % (hour, minute) if has_time else ""
        task["reminder"] = bool(enabled and has_time)
        if task.get("recurrence"):
            task["recurrence"]["time"] = task["time"]
        save_quest_data()
        renpy.hide_screen("task_reminder_screen")
        if enabled:
            renpy.notify("Horario guardado. " + quest_reminder_status())
        else:
            renpy.notify("Horario guardado sin aviso en el teléfono.")

    config.after_load_callbacks.append(lambda: quest_sync_reminders(force=True))

init python:
    build.android_permissions += ["android.permission.POST_NOTIFICATIONS",
        "android.permission.RECEIVE_BOOT_COMPLETED", "android.permission.SCHEDULE_EXACT_ALARM"]
