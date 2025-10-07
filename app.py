import streamlit as st
import pandas as pd
import datetime
from datetime import date, timedelta
import json
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Настройка страницы
st.set_page_config(
    page_title="RISE System 🚀",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Стили CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #FF4B4B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #262730;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #FF4B4B;
    }
    .habit-streak {
        font-size: 1.5rem;
        font-weight: bold;
        color: #00D4AA;
    }
    .section-header {
        border-bottom: 2px solid #FF4B4B;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .quick-action-btn {
        width: 100%;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)

class RISEApp:
    def __init__(self):
        self.init_session_state()
    
    def init_session_state(self):
        """Инициализация всех данных приложения"""
        defaults = {
            'habits': [],
            'energy_data': [],
            'focus_sessions': [],
            'progress_data': [],
            'challenges': [],
            'journal_entries': [],
            'weekly_plans': [],
            'user_profile': {
                'name': '',
                'goals': [],
                'values': []
            },
            'current_section': '📊 Дашборд'  # Добавляем начальное значение
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def save_data(self):
        """Сохранение данных в файл (для демо - в session state)"""
        pass
    
    def dashboard_section(self):
        """Главная панель управления"""
        st.markdown('<div class="main-header">🚀 RISE System</div>', unsafe_allow_html=True)
        
        # Быстрая статистика
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_habits = len(st.session_state.habits)
            active_streaks = sum(habit.get('streak', 0) for habit in st.session_state.habits)
            st.metric("Активные привычки", total_habits, f"Стрик: {active_streaks}")
        
        with col2:
            focus_hours = sum(session.get('duration', 0) for session in st.session_state.focus_sessions) / 60
            st.metric("Часы фокуса", f"{focus_hours:.1f}h")
        
        with col3:
            if st.session_state.energy_data:
                avg_energy = sum(entry.get('overall', 0) for entry in st.session_state.energy_data[-7:]) / min(7, len(st.session_state.energy_data))
                st.metric("Средняя энергия", f"{avg_energy:.1f}/10")
            else:
                st.metric("Средняя энергия", "0/10")
        
        with col4:
            completed_challenges = len([c for c in st.session_state.challenges if c.get('completed', False)])
            st.metric("Завершено челленджей", completed_challenges)
        
        # Графики прогресса
        col1, col2 = st.columns(2)
        
        with col1:
            self._plot_habits_progress()
        
        with col2:
            self._plot_energy_trend()
        
        # Быстрые действия - ИСПРАВЛЕННАЯ ВЕРСИЯ
        st.markdown("### 🎯 Быстрые действия")
        quick_col1, quick_col2, quick_col3 = st.columns(3)
        
        with quick_col1:
            if st.button("📝 Вечерний анализ", use_container_width=True, key="quick_journal"):
                st.session_state.current_section = "📝 Дневники"
                st.rerun()
        
        with quick_col2:
            if st.button("💪 Отметить привычки", use_container_width=True, key="quick_habits"):
                st.session_state.current_section = "📈 Трекеры"
                st.rerun()
        
        with quick_col3:
            if st.button("🎯 Поставить цель", use_container_width=True, key="quick_planning"):
                st.session_state.current_section = "🎯 Планирование"
                st.rerun()
    
    def _plot_habits_progress(self):
        """График прогресса привычек"""
        if not st.session_state.habits:
            st.info("Добавьте привычки для отслеживания прогресса")
            return
        
        habit_names = [habit['name'] for habit in st.session_state.habits]
        habit_streaks = [habit.get('streak', 0) for habit in st.session_state.habits]
        
        fig = px.bar(
            x=habit_streaks,
            y=habit_names,
            orientation='h',
            title="Прогресс привычек (дни)",
            labels={'x': 'Дней подряд', 'y': ''}
        )
        fig.update_traces(marker_color='#00D4AA')
        st.plotly_chart(fig, use_container_width=True)
    
    def _plot_energy_trend(self):
        """График тренда энергии"""
        if len(st.session_state.energy_data) < 2:
            st.info("Заполните трекер энергии для построения графиков")
            return
        
        # Создаем данные для графика
        dates = []
        energy_levels = []
        
        for entry in st.session_state.energy_data[-7:]:
            if 'date' in entry and 'overall' in entry:
                dates.append(entry['date'])
                energy_levels.append(entry['overall'])
        
        if len(dates) > 1:
            fig = px.line(
                x=dates, 
                y=energy_levels,
                title="Тренд энергии (7 дней)",
                labels={'y': 'Общая энергия', 'x': 'Дата'}
            )
            fig.update_traces(line_color='#FF4B4B')
            st.plotly_chart(fig, use_container_width=True)
    
    def diagnostics_section(self):
        """Раздел диагностики"""
        st.markdown('<div class="section-header"><h2>🔍 Диагностика состояния</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📋 Чек-лист", "⏱️ Аудит времени", "📊 Анализ"])
        
        with tab1:
            self._diagnostics_checklist()
        
        with tab2:
            self._time_audit()
        
        with tab3:
            self._analytics()
    
    def _diagnostics_checklist(self):
        """Чек-лист диагностики"""
        st.subheader("Оцените текущее состояние")
        
        categories = {
            "🧠 Осознанность": [
                "Проверяю телефон сразу после пробуждения",
                "Часто не помню, что делал последний час", 
                "Действую на автопилоте большую часть дня",
                "Не могу сосредоточиться дольше 20 минут",
                "Постоянно отвлекаюсь на уведомления"
            ]
        }
        
        scores = {}
        for category, statements in categories.items():
            st.write(f"**{category}**")
            score = 0
            for i, statement in enumerate(statements):
                if st.checkbox(statement, key=f"diag_{category}_{i}"):
                    score += 1
            scores[category] = score
            st.progress(score/5, text=f"Результат: {score}/5")
        
        total_score = sum(scores.values())
        st.metric("Общий результат", f"{total_score}/5")
    
    def _time_audit(self):
        """Аудит времени"""
        st.subheader("Аудит использования времени")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Распределение времени**")
            high_value = st.slider("Высокоценная деятельность", 0, 24, 4)
            necessary = st.slider("Необходимая деятельность", 0, 24, 8)
            empty = st.slider("Пустая деятельность", 0, 24, 3)
        
        with col2:
            total_hours = high_value + necessary + empty
            if total_hours > 24:
                st.error(f"⚠️ Сумма часов превышает 24! ({total_hours}h)")
            else:
                st.success(f"✅ Осталось часов: {24 - total_hours}")
            
            # Круговая диаграмма
            categories = {
                'Высокоценная': high_value,
                'Необходимая': necessary,
                'Пустая': empty
            }
            
            fig = px.pie(
                values=list(categories.values()),
                names=list(categories.keys()),
                title="Распределение времени"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _analytics(self):
        """Аналитика прогресса"""
        st.subheader("Аналитика и статистика")
        
        if not st.session_state.energy_data:
            st.info("Заполните данные для просмотра аналитики")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Дней отслежено", len(st.session_state.energy_data))
        
        with col2:
            if len(st.session_state.energy_data) > 0:
                avg_energy = sum(entry.get('overall', 0) for entry in st.session_state.energy_data) / len(st.session_state.energy_data)
                st.metric("Средняя энергия", f"{avg_energy:.1f}/10")
    
    def trackers_section(self):
        """Раздел трекеров"""
        st.markdown('<div class="section-header"><h2>📈 Системные трекеры</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3, tab4 = st.tabs(["💪 Привычки", "⚡ Энергия", "🎯 Фокус", "📊 Прогресс"])
        
        with tab1:
            self._habits_tracker()
        
        with tab2:
            self._energy_tracker()
        
        with tab3:
            self._focus_tracker()
        
        with tab4:
            self._progress_tracker()
    
    def _habits_tracker(self):
        """Трекер привычек"""
        st.subheader("Трекер привычек")
        
        # Добавление новой привычки
        col1, col2 = st.columns([3, 1])
        with col1:
            new_habit = st.text_input("Новая привычка", placeholder="Например: Утренняя зарядка 15 минут", key="new_habit_input")
        with col2:
            if st.button("Добавить", use_container_width=True, key="add_habit_btn") and new_habit:
                st.session_state.habits.append({
                    'name': new_habit,
                    'streak': 0,
                    'created_date': date.today().isoformat(),
                    'history': []
                })
                st.success(f"Привычка '{new_habit}' добавлена!")
                st.rerun()
        
        st.divider()
        
        # Список привычек
        if not st.session_state.habits:
            st.info("🎯 Добавьте первую привычку для отслеживания")
            return
        
        today = date.today().isoformat()
        
        for i, habit in enumerate(st.session_state.habits):
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.write(f"**{habit['name']}**")
                if habit['streak'] > 0:
                    st.write(f"🔥 Стрик: {habit['streak']} дней")
            
            with col2:
                if st.button("✅ Выполнено", key=f"done_{i}"):
                    if today not in habit['history']:
                        habit['streak'] += 1
                        habit['history'].append(today)
                        st.success(f"Отличная работа! Стрик: {habit['streak']} дней")
                        st.rerun()
            
            with col3:
                if st.button("❌ Пропуск", key=f"miss_{i}"):
                    habit['streak'] = 0
                    st.warning("Стрик сброшен. Начните заново!")
                    st.rerun()
            
            with col4:
                if st.button("🗑️", key=f"delete_{i}"):
                    st.session_state.habits.pop(i)
                    st.rerun()
            
            st.divider()
    
    def _energy_tracker(self):
        """Трекер энергии"""
        st.subheader("Трекер энергии")
        
        today = date.today().isoformat()
        
        # Проверяем, не заполнена ли уже энергия на сегодня
        today_energy = next((entry for entry in st.session_state.energy_data if entry.get('date') == today), None)
        
        if today_energy:
            st.success("✅ Энергия на сегодня уже заполнена!")
            st.write(f"**Физическая:** {today_energy['physical']}/10")
            st.write(f"**Ментальная:** {today_energy['mental']}/10") 
            st.write(f"**Эмоциональная:** {today_energy['emotional']}/10")
            st.write(f"**Общая:** {today_energy['overall']}/10")
            
            if st.button("Редактировать запись", key="edit_energy"):
                st.session_state.energy_data = [entry for entry in st.session_state.energy_data if entry.get('date') != today]
                st.rerun()
            
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Физическая энергия**")
            physical = st.slider("Уровень физической энергии", 1, 10, 5, key="physical_energy")
        
        with col2:
            st.write("**Ментальная энергия**")
            mental = st.slider("Уровень ментальной энергии", 1, 10, 5, key="mental_energy")
        
        with col3:
            st.write("**Эмоциональная энергия**")
            emotional = st.slider("Уровень эмоциональной энергии", 1, 10, 5, key="emotional_energy")
        
        overall = (physical + mental + emotional) / 3
        
        st.metric("🌀 Общий уровень энергии", f"{overall:.1f}/10")
        
        factors = st.text_area("📝 Что влияло на энергию сегодня?", 
                             placeholder="Хороший сон, стресс на работе, продуктивная тренировка...",
                             key="energy_factors")
        
        if st.button("💾 Сохранить данные энергии", key="save_energy"):
            energy_entry = {
                'date': today,
                'physical': physical,
                'mental': mental, 
                'emotional': emotional,
                'overall': round(overall, 1),
                'factors': factors
            }
            st.session_state.energy_data.append(energy_entry)
            st.success("Данные энергии сохранены!")
            st.rerun()
    
    def _focus_tracker(self):
        """Трекер фокуса"""
        st.subheader("Трекер глубокой работы")
        
        with st.form("focus_session_form", key="focus_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                task = st.text_input("🎯 Задача", placeholder="Над чем работаете?", key="focus_task")
                start_time = st.time_input("⏰ Время начала", datetime.time(9, 0), key="start_time")
                distractions = st.number_input("🌀 Количество отвлечений", 0, 50, 0, key="distractions")
            
            with col2:
                end_time = st.time_input("⏱️ Время окончания", datetime.time(11, 0), key="end_time")
                duration = (datetime.datetime.combine(date.today(), end_time) - 
                          datetime.datetime.combine(date.today(), start_time))
                st.write(f"⏳ Длительность: {duration.seconds // 3600} ч {(duration.seconds % 3600) // 60} мин")
                quality = st.slider("⭐ Качество работы", 1, 10, 7, key="quality")
            
            notes = st.text_area("📝 Заметки о сессии", placeholder="Что получилось хорошо? Что можно улучшить?", key="focus_notes")
            
            if st.form_submit_button("💾 Зафиксировать сессию", key="submit_focus"):
                if task:
                    focus_session = {
                        'date': date.today().isoformat(),
                        'task': task,
                        'start_time': start_time.isoformat(),
                        'end_time': end_time.isoformat(),
                        'duration': duration.seconds // 60,
                        'distractions': distractions,
                        'quality': quality,
                        'notes': notes
                    }
                    st.session_state.focus_sessions.append(focus_session)
                    st.success("✅ Сессия глубокой работы сохранена!")
                    st.rerun()
                else:
                    st.error("❌ Введите задачу для сессии")
    
    def _progress_tracker(self):
        """Трекер прогресса"""
        st.subheader("Трекер прогресса 1% в день")
        
        daily_wins = st.text_area("🎉 Сегодняшние маленькие победы:", 
                                placeholder="Прочитал 20 страниц, сделал зарядку, выучил новое слово...",
                                key="daily_wins")
        
        improvements = st.text_area("📈 Как стали на 1% лучше сегодня?",
                                  placeholder="Улучшил навык..., Понял..., Научился...",
                                  key="improvements")
        
        if st.button("💾 Сохранить прогресс", key="save_progress"):
            progress_entry = {
                'date': date.today().isoformat(),
                'wins': daily_wins,
                'improvements': improvements
            }
            st.session_state.progress_data.append(progress_entry)
            st.success("Прогресс сохранен!")
    
    def challenges_section(self):
        """Раздел челленджей"""
        st.markdown('<div class="section-header"><h2>⚡ Челенджи трансформации</h2></div>', unsafe_allow_html=True)
        
        challenge_type = st.selectbox("Выберите тип челленджа", [
            "🔌 Цифровой детокс 48 часов",
            "📱 Осознанное использование 7 дней"
        ], key="challenge_select")
        
        if challenge_type == "🔌 Цифровой детокс 48 часов":
            self._digital_detox_challenge()
    
    def _digital_detox_challenge(self):
        """Челендж цифрового детокса"""
        st.subheader("🔌 Цифровой детокс 48 часов")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**✅ Разрешено:**")
            st.write("- 📞 Голосовые звонки")
            st.write("- 💬 SMS/мессенджеры (только срочное)")
        
        with col2:
            st.write("**❌ Запрещено:**")
            st.write("- 📱 Соцсети и мессенджеры")
            st.write("- 🎬 Развлекательный контент")
        
        if st.button("🎯 Начать челлендж", key="start_detox"):
            st.success("🚀 Челлендж начат! Удачи в цифровом детоксе!")
            st.balloons()
    
    def planning_section(self):
        """Раздел планирования"""
        st.markdown('<div class="section-header"><h2>🎯 Планирование и цели</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["📅 Недельное планирование", "🎯 Ежедневный фокус"])
        
        with tab1:
            self._weekly_planning()
        
        with tab2:
            self._daily_focus()
    
    def _weekly_planning(self):
        """Недельное планирование"""
        st.subheader("📅 План на неделю")
        
        week_start = st.date_input("Начало недели", 
                                 date.today() - timedelta(days=date.today().weekday()),
                                 key="week_start")
        
        main_goal = st.text_input("🎯 Главная цель недели", 
                                placeholder="Что самое важное нужно достичь на этой неделе?",
                                key="main_goal")
        
        if st.button("💾 Сохранить недельный план", key="save_weekly_plan"):
            weekly_plan = {
                'week_start': week_start.isoformat(),
                'main_goal': main_goal,
                'created_date': date.today().isoformat()
            }
            st.session_state.weekly_plans.append(weekly_plan)
            st.success("Недельный план сохранен!")
    
    def _daily_focus(self):
        """Ежедневный фокус"""
        st.subheader("🎯 Фокус на сегодня")
        
        most_important = st.text_input("⭐ Самое важное дело сегодня", 
                                     placeholder="Что сделает день успешным?",
                                     key="most_important")
        
        why_important = st.text_area("💭 Почему это важно?",
                                   placeholder="Как это приблизит к целям?",
                                   key="why_important")
        
        if st.button("🎯 Установить фокус на день", key="set_daily_focus"):
            st.success("Дневной фокус установлен! Удачи в продуктивной работе!")
            st.balloons()
    
    def journals_section(self):
        """Раздел дневников"""
        st.markdown('<div class="section-header"><h2>📝 Дневники и рефлексия</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔄 Еженедельная трансформация", "🤖 Партнерство с AI"])
        
        with tab1:
            self._transformation_journal()
    
    def _transformation_journal(self):
        """Дневник трансформации"""
        st.subheader("🔄 Еженедельные размышления")
        
        week_number = st.number_input("Номер недели", 1, 52, 1, key="week_number")
        
        achievement = st.text_area("🏆 Главное достижение недели",
                                 placeholder="Что самое значительное удалось сделать?",
                                 key="achievement")
        
        lesson = st.text_area("📚 Главный урок недели",
                            placeholder="Чему научились? Что можно улучшить?",
                            key="lesson")
        
        if st.button("💾 Сохранить недельный дневник", key="save_journal"):
            journal_entry = {
                'week': week_number,
                'achievement': achievement,
                'lesson': lesson,
                'date': date.today().isoformat()
            }
            st.session_state.journal_entries.append(journal_entry)
            st.success("Еженедельный дневник сохранен!")
    
    def emergency_section(self):
        """Раздел экстренной помощи"""
        st.markdown('<div class="section-header"><h2>🆘 Экстренная помощь</h2></div>', unsafe_allow_html=True)
        
        situation = st.selectbox("Выберите ситуацию", [
            "💔 Сорвался и пропустил несколько дней",
            "📉 Нет видимых результатов", 
            "🔥 Выгорание и апатия"
        ], key="emergency_select")
        
        if situation == "💔 Сорвался и пропустил несколько дней":
            self._recovery_protocol()
    
    def _recovery_protocol(self):
        """Протокол восстановления после срыва"""
        st.subheader("💔 Восстановление после срыва")
        
        st.write("""
        **❌ НЕ ДЕЛАЙ:**
        - ✗ Не занимайся самобичеванием
        - ✗ Не жди понедельника  
        - ✗ Не усложняй систему
        
        **✅ ДЕЛАЙ:**
        - ✔ Прости себя (это нормально)
        - ✔ Начни прямо сейчас
        - ✔ Упрости на время
        """)
        
        immediate_action = st.text_input("🎯 Первое действие прямо сейчас", 
                                       placeholder="Сделаю 5 отжиманий, прочитаю 1 страницу...",
                                       key="immediate_action")
        
        if st.button("🔄 Начать восстановление", key="start_recovery"):
            st.success("Восстановление начато! Помните: путь не линейный, главное - продолжать.")
            st.balloons()
    
    def settings_section(self):
        """Настройки приложения"""
        st.markdown('<div class="section-header"><h2>⚙️ Настройки и профиль</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["👤 Профиль", "📊 Данные"])
        
        with tab1:
            self._user_profile()
        
        with tab2:
            self._data_management()
    
    def _user_profile(self):
        """Настройки профиля пользователя"""
        st.subheader("👤 Личный профиль")
        
        name = st.text_input("Имя", value=st.session_state.user_profile.get('name', ''), key="user_name")
        
        if st.button("💾 Сохранить профиль", key="save_profile"):
            st.session_state.user_profile['name'] = name
            st.success("Профиль сохранен!")
    
    def _data_management(self):
        """Управление данными"""
        st.subheader("📊 Управление данными")
        
        if st.button("🗑️ Сбросить все данные", type="secondary", key="reset_data"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            self.init_session_state()
            st.success("Все данные сброшены! Приложение перезагружено.")
            st.rerun()
    
    def run(self):
        """Запуск приложения"""
        
        # Боковая панель навигации
        with st.sidebar:
            st.markdown('<div class="main-header">🚀 RISE</div>', unsafe_allow_html=True)
            
            # Если пользователь указал имя, показываем приветствие
            if st.session_state.user_profile.get('name'):
                st.write(f"Привет, **{st.session_state.user_profile['name']}**! 👋")
            
            # Навигация
            st.divider()
            sections = {
                "📊 Дашборд": self.dashboard_section,
                "🔍 Диагностика": self.diagnostics_section, 
                "📈 Трекеры": self.trackers_section,
                "⚡ Челенджи": self.challenges_section,
                "🎯 Планирование": self.planning_section,
                "📝 Дневники": self.journals_section,
                "🆘 Помощь": self.emergency_section,
                "⚙️ Настройки": self.settings_section
            }
            
            # Используем текущую секцию из session state
            selected_section = st.radio("Навигация", list(sections.keys()), 
                                      index=list(sections.keys()).index(st.session_state.current_section),
                                      key="nav_radio")
            
            # Обновляем текущую секцию при изменении в сайдбаре
            if selected_section != st.session_state.current_section:
                st.session_state.current_section = selected_section
                st.rerun()
            
            st.divider()
            
            # Быстрая статистика в сайдбаре
            st.write("**📈 Быстрая статистика:**")
            total_habits = len(st.session_state.habits)
            active_streaks = sum(habit.get('streak', 0) for habit in st.session_state.habits)
            
            st.write(f"Привычки: **{total_habits}**")
            st.write(f"Активные стрики: **{active_streaks}**")
        
        # Отображение выбранного раздела
        sections[st.session_state.current_section]()

# Запуск приложения
if __name__ == "__main__":
    app = RISEApp()
    app.run()
