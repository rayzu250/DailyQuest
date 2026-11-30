# Valida la edición de la repetición de una tarea existente.
testsuite recurrence_edit:
    before testcase:
        python:
            assert "runtime-saves" in config.savedir.replace("\\", "/")
        run Jump("main_menu_todo")
        run Function(quest_navigate)
        python:
            store.tasks = []
            store.task_lists = ["General", "Escuela"]
            store.current_list = "General"
            store.completed_tasks = 0
            store.new_subtask = ""
            persistent.quest_document = None
            persistent.school_stage = "primaria"
            store.world_progress = {}
            store.stage_themes = {}
            store.current_theme = "bosque"

    testcase weekly_change:
        python:
            _test.timeout = 20.0
            add_new_task("Leer", recurrence={"freq": "semanal", "days": [0, 1, 2, 3, 4], "time": ""})
        run Show("task_detail_screen", i=0)
        # El botón vive al final del detalle, dentro del área desplazable.
        scroll amount 1 pos (900, 1200) until "Cambiar repetición"
        click "Cambiar repetición"
        assert screen "edit_recurrence_screen"
        python:
            assert store.new_rec_freq == "semanal", store.new_rec_freq
            assert sorted(store.new_rec_days) == [0, 1, 2, 3, 4], store.new_rec_days
        click "Lun"
        click "Mié"
        click "Vie"
        click "Guardar repetición"
        python:
            assert not renpy.get_screen("edit_recurrence_screen"), "editor abierto"
            assert tasks[0]["recurrence"]["freq"] == "semanal"
            assert tasks[0]["recurrence"]["days"] == [1, 3], tasks[0]["recurrence"]
            assert recurrence_description(tasks[0]) == "Cada mar, jue", recurrence_description(tasks[0])
            _test.timeout = 5.0

    testcase monthly_change:
        python:
            _test.timeout = 20.0
            add_new_task("Rendir cuentas", recurrence={"freq": "mensual", "days": [1], "time": ""})
            open_edit_recurrence(0)
        assert screen "edit_recurrence_screen"
        click "Elegir días del mes"
        click "15"
        click "Guardar repetición"
        python:
            assert tasks[0]["recurrence"]["freq"] == "mensual"
            assert tasks[0]["recurrence"]["days"] == [15], tasks[0]["recurrence"]
            assert next_occurrence(tasks[0], (2027, 3, 1)) == (2027, 3, 15), next_occurrence(tasks[0], (2027, 3, 1))
            _test.timeout = 5.0

    testcase empty_days:
        python:
            _test.timeout = 20.0
            add_new_task("Ordenar", recurrence={"freq": "semanal", "days": [0], "time": ""})
            open_edit_recurrence(0)
        click "Elegir días de la semana"
        click "Guardar repetición"
        # Sin días no se guarda: la pantalla sigue abierta y la regla no cambia.
        assert screen "edit_recurrence_screen"
        assert screen "notify"
        python:
            assert tasks[0]["recurrence"]["days"] == [0], tasks[0]["recurrence"]
            _test.timeout = 5.0
        run Hide("edit_recurrence_screen")

    testcase to_none:
        python:
            _test.timeout = 20.0
            add_new_task("Una vez")
            tasks[0]["time"] = "10:00"
            tasks[0]["reminder"] = True
            open_edit_recurrence(0)
        assert screen "edit_recurrence_screen"
        click "Guardar repetición"
        python:
            # Una tarea que no repetía conserva su hora y su recordatorio.
            assert tasks[0]["recurrence"] is None
            assert tasks[0]["time"] == "10:00" and tasks[0]["reminder"], (tasks[0]["time"], tasks[0]["reminder"])
            set_recurrence(0, "semanal", [0], "08:30")
            tasks[0]["deadline"] = (2030, 1, 1)
            tasks[0]["reminder"] = True
            open_edit_recurrence(0)
        click "Una vez"
        click "Guardar repetición"
        python:
            assert tasks[0]["recurrence"] is None, tasks[0]["recurrence"]
            assert tasks[0]["time"] == "08:30", tasks[0]["time"]
            assert tasks[0]["reminder"], "el aviso con fecha válida no se pierde"
            assert recurrence_description(tasks[0]) == ""
            _test.timeout = 5.0

    testcase series_after_edit:
        python:
            _test.timeout = 20.0
            add_new_task("Repaso", recurrence={"freq": "semanal", "days": [0, 1, 2, 3, 4], "time": ""})
            open_edit_recurrence(0)
        click "Lun"
        click "Mié"
        click "Vie"
        click "Guardar repetición"
        python:
            assert tasks[0]["recurrence"]["days"] == [1, 3], tasks[0]["recurrence"]
            complete_task(0)
            assert len(tasks) == 2, len(tasks)
            child = tasks[1]
            assert tasks[0]["next_task_id"] == child["id"]
            assert child["recurrence"]["freq"] == "semanal", child["recurrence"]
            assert child["recurrence"]["days"] == [1, 3], child["recurrence"]
            # La copia nace en el siguiente martes o jueves, nunca en lunes.
            import datetime as _test_dt
            assert _test_dt.date(*child["deadline"]).weekday() in (1, 3), child["deadline"]
            _test.timeout = 5.0
