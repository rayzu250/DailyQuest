# Valida la fecha límite más lejana de cada lista.
testsuite list_end_date:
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

    testcase furthest_deadline:
        python:
            _test.timeout = 20.0
            add_new_task("Preparar examen")
            add_subtask(0, "Leer el tema")
            set_subtask_deadline(0, 0, (2030, 5, 1))
            add_subtask(0, "Repasar")
            set_subtask_deadline(0, 1, (2030, 6, 1))
            add_new_task("Entregar proyecto")
            set_deadline(1, (2030, 7, 1))
            add_new_task("Tarea vieja")
            set_deadline(2, (2031, 1, 1))
            complete_task(2)
            add_new_task("Clase de música")
            move_task(3, "Escuela")
            set_deadline(3, (2032, 1, 1))
            # Las completadas y las de otras listas no cuentan.
            assert list_end_date("General") == (2030, 7, 1), list_end_date("General")
            assert list_end_date("Escuela") == (2032, 1, 1), list_end_date("Escuela")
            assert list_end_date("No existe") is None
            _test.timeout = 5.0
