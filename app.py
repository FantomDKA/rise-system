import streamlit as st
import pandas as pd
import datetime
from datetime import date, timedelta
import json
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import base64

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
            }
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def save_data(self):
        """Сохранение данных в файл (для демо - в session state)"""
        # В реальном приложении здесь будет сохранение в базу данных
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
        
        # Быстрые действия
        st.markdown("### 🎯 Быстрые действия")
        quick_col1, quick_col2, quick_col3 = st.columns(3)
        
        with quick_col1:
            if st.button("📝 Вечерний анализ", use_container_width=True):
                st.session_state.current_section = "Дневники"
                st.rerun()
        
        with quick_col2:
            if st.button("💪 Отметить привычки", use_container_width=True):
                st.session_state.current_section = "Трекеры"
                st.rerun()
        
        with quick_col3:
            if st.button("🎯 Поставить цель", use_container_width=True):
                st.session_state.current_section = "Планирование"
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
        
        df = pd.DataFrame(st.session_state.energy_data[-7:])
        if 'date' in df.columns and 'overall' in df.columns:
            fig = px.line(
                df, 
                x='date', 
                y='overall',
                title="Тренд энергии (7 дней)",
                labels={'overall': 'Общая энергия', 'date': 'Дата'}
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
            ],
            "💪 Дисциплина": [
                "Откладываю важные дела 'на потом'",
                "Нарушаю обещания, данные себе",
                "Жду мотивации, чтобы начать действовать", 
                "Не имею чётких ритуалов и привычек",
                "Часто оправдываю себя внешними обстоятельствами"
            ],
            "🎯 Цель и смысл": [
                "Не знаю, чего по-настоящему хочу",
                "Работаю/учусь без внутреннего огня",
                "Не могу объяснить, зачем делаю то, что делаю",
                "Чувствую, что жизнь проходит мимо", 
                "Завидую чужим успехам вместо радости за них"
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
            st.divider()
        
        total_score = sum(scores.values())
        max_score = len(categories) * 5
        
        st.metric("Общий результат", f"{total_score}/{max_score}")
        
        if total_score <= 5:
            st.success("🎉 Вы на пути к улучшению! Продолжайте усиливать систему.")
        elif total_score <= 10:
            st.warning("⚡ Переходная зона. Сосредоточьтесь на дисциплине.")
        else:
            st.error("🚨 Рекомендуется начать с цифрового детокса и одной привычки.")
    
    def _time_audit(self):
        """Аудит времени"""
        st.subheader("Аудит использования времени")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Распределение времени**")
            categories = {
                "Высокоценная деятельность": st.slider("Работа над целями, обучение", 0, 24, 4),
                "Необходимая деятельность": st.slider("Быт, коммуникация, восстановление", 0, 24, 8), 
                "Пустая деятельность": st.slider("Бессмысленное потребление", 0, 24, 3)
            }
        
        with col2:
            total_hours = sum(categories.values())
            if total_hours > 24:
                st.error(f"⚠️ Сумма часов превышает 24! ({total_hours}h)")
            else:
                st.success(f"✅ Осталось часов: {24 - total_hours}")
            
            # Круговая диаграмма
            fig = px.pie(
                values=list(categories.values()),
                names=list(categories.keys()),
                title="Распределение времени"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.text_area("**Анализ дня:**", placeholder="Что можно улучшить в распределении времени? Какие активности были наиболее ценными?")
    
    def _analytics(self):
        """Аналитика прогресса"""
        st.subheader("Аналитика и статистика")
        
        if not st.session_state.energy_data:
            st.info("Заполните данные для просмотра аналитики")
            return
        
        # Создаем датафрейм для анализа
        energy_df = pd.DataFrame(st.session_state.energy_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Дней отслежено", len(energy_df))
            if len(energy_df) > 1:
                trend = energy_df['overall'].iloc[-1] - energy_df['overall'].iloc[0]
                st.metric("Изменение энергии", f"{trend:+.1f}")
        
        with col2:
            if len(energy_df) > 0:
                avg_energy = energy_df['overall'].mean()
                max_energy = energy_df['overall'].max()
                st.metric("Средняя энергия", f"{avg_energy:.1f}/10")
                st.metric("Максимальная энергия", f"{max_energy:.1f}/10")
    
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
            new_habit = st.text_input("Новая привычка", placeholder="Например: Утренняя зарядка 15 минут")
        with col2:
            if st.button("Добавить", use_container_width=True) and new_habit:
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
            
            if st.button("Редактировать запись"):
                today_energy = None
                st.rerun()
            
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Физическая энергия**")
            physical = st.slider("Уровень физической энергии", 1, 10, 5, key="physical_energy")
            st.write("💪 Сила, бодрость, здоровье")
        
        with col2:
            st.write("**Ментальная энергия**")
            mental = st.slider("Уровень ментальной энергии", 1, 10, 5, key="mental_energy")
            st.write("🧠 Фокус, концентрация, ясность")
        
        with col3:
            st.write("**Эмоциональная энергия**")
            emotional = st.slider("Уровень эмоциональной энергии", 1, 10, 5, key="emotional_energy")
            st.write("😊 Настроение, мотивация, удовлетворение")
        
        overall = (physical + mental + emotional) / 3
        
        st.metric("🌀 Общий уровень энергии", f"{overall:.1f}/10")
        
        factors = st.text_area("📝 Что влияло на энергию сегодня?", 
                             placeholder="Хороший сон, стресс на работе, продуктивная тренировка, конфликт...")
        
        if st.button("💾 Сохранить данные энергии"):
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
        
        with st.form("focus_session_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                task = st.text_input("🎯 Задача", placeholder="Над чем работаете?")
                start_time = st.time_input("⏰ Время начала", datetime.time(9, 0))
                distractions = st.number_input("🌀 Количество отвлечений", 0, 50, 0)
            
            with col2:
                end_time = st.time_input("⏱️ Время окончания", datetime.time(11, 0))
                duration = (datetime.datetime.combine(date.today(), end_time) - 
                          datetime.datetime.combine(date.today(), start_time))
                st.write(f"⏳ Длительность: {duration.seconds // 3600} ч {(duration.seconds % 3600) // 60} мин")
                quality = st.slider("⭐ Качество работы", 1, 10, 7)
            
            notes = st.text_area("📝 Заметки о сессии", placeholder="Что получилось хорошо? Что можно улучшить?")
            
            if st.form_submit_button("💾 Зафиксировать сессию"):
                if task:
                    focus_session = {
                        'date': date.today().isoformat(),
                        'task': task,
                        'start_time': start_time.isoformat(),
                        'end_time': end_time.isoformat(),
                        'duration': duration.seconds // 60,  # в минутах
                        'distractions': distractions,
                        'quality': quality,
                        'notes': notes
                    }
                    st.session_state.focus_sessions.append(focus_session)
                    st.success("✅ Сессия глубокой работы сохранена!")
                    st.rerun()
                else:
                    st.error("❌ Введите задачу для сессии")
        
        # История сессий
        if st.session_state.focus_sessions:
            st.subheader("📊 История сессий")
            focus_df = pd.DataFrame(st.session_state.focus_sessions[-10:])  # Последние 10 сессий
            if not focus_df.empty:
                st.dataframe(focus_df[['date', 'task', 'duration', 'quality']], use_container_width=True)
    
    def _progress_tracker(self):
        """Трекер прогресса"""
        st.subheader("Трекер прогресса 1% в день")
        
        # Ежедневные победы
        st.write("**🎉 Сегодняшние маленькие победы:**")
        daily_wins = st.text_area("Что хорошего сегодня сделали?", 
                                placeholder="Прочитал 20 страниц, сделал зарядку, выучил новое слово...")
        
        improvements = st.text_area("📈 Как стали на 1% лучше сегодня?",
                                  placeholder="Улучшил навык..., Понял..., Научился...")
        
        if st.button("💾 Сохранить прогресс"):
            progress_entry = {
                'date': date.today().isoformat(),
                'wins': daily_wins,
                'improvements': improvements
            }
            st.session_state.progress_data.append(progress_entry)
            st.success("Прогресс сохранен!")
        
        # История прогресса
        if st.session_state.progress_data:
            st.subheader("📅 История прогресса")
            for entry in st.session_state.progress_data[-5:]:  # Последние 5 записей
                with st.expander(f"📅 {entry['date']}"):
                    if entry.get('wins'):
                        st.write(f"**Победы:** {entry['wins']}")
                    if entry.get('improvements'):
                        st.write(f"**Улучшения:** {entry['improvements']}")
    
    def challenges_section(self):
        """Раздел челленджей"""
        st.markdown('<div class="section-header"><h2>⚡ Челенджи трансформации</h2></div>', unsafe_allow_html=True)
        
        challenge_type = st.selectbox("Выберите тип челленджа", [
            "🔌 Цифровой детокс 48 часов",
            "📱 Осознанное использование 7 дней", 
            "🎨 Создание вместо потребления 21 день",
            "💪 Интенсив фокуса 7 дней"
        ])
        
        if challenge_type == "🔌 Цифровой детокс 48 часов":
            self._digital_detox_challenge()
        elif challenge_type == "📱 Осознанное использование 7 дней":
            self._mindful_usage_challenge()
    
    def _digital_detox_challenge(self):
        """Челендж цифрового детокса"""
        st.subheader("🔌 Цифровой детокс 48 часов")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**✅ Разрешено:**")
            st.write("- 📞 Голосовые звонки")
            st.write("- 💬 SMS/мессенджеры (только срочное)")
            st.write("- 📚 Офлайн-работа с документами")
        
        with col2:
            st.write("**❌ Запрещено:**")
            st.write("- 📱 Соцсети и мессенджеры")
            st.write("- 🎬 Развлекательный контент")
            st.write("- 🤖 AI-помощники и рекомендации")
        
        st.divider()
        
        # Трекер детокса
        st.write("**📊 Трекер детокса:**")
        
        day1_col1, day1_col2, day1_col3 = st.columns(3)
        
        with day1_col1:
            st.write("**🌅 День 1 - Утро**")
            phone_reaches = st.number_input("Раз потянулся к телефону", 0, 50, 0, key="detox_reaches")
            feelings = st.text_input("Что чувствовал", key="detox_feelings")
        
        with day1_col2:
            st.write("**🌞 День 1 - День**")
            hard_moment = st.text_input("Самый сложный момент", key="detox_hard")
            what_helped = st.text_input("Что помогло удержаться", key="detox_help")
        
        with day1_col3:
            st.write("**🌙 День 1 - Вечер**")
            energy_level = st.slider("Уровень энергии", 1, 10, 5, key="detox_energy")
            communication = st.slider("Качество общения", 1, 10, 5, key="detox_comm")
        
        insights = st.text_area("💡 Главные инсайты и осознания")
        
        if st.button("🎯 Начать челлендж"):
            st.success("🚀 Челлендж начат! Удачи в цифровом детоксе!")
            st.balloons()
    
    def _mindful_usage_challenge(self):
        """Челендж осознанного использования"""
        st.subheader("📱 Осознанное использование 7 дней")
        
        st.write("""
        **Цель:** Разорвать зависимость от смартфона
        
        **План:**
        - День 1-2: 📊 Диагностика использования
        - День 3-4: 🔌 Микро-отключения  
        - День 5-7: 🎯 Осознанное использование
        """)
        
        # Трекер прогресса
        days = ["День 1", "День 2", "День 3", "День 4", "День 5", "День 6", "День 7"]
        
        for day in days:
            with st.expander(f"{day}"):
                col1, col2 = st.columns(2)
                with col1:
                    screen_time = st.number_input(f"Время в телефоне (часы)", 0.0, 24.0, 2.0, key=f"screen_{day}")
                    unlocks = st.number_input(f"Разблокировок", 0, 200, 50, key=f"unlocks_{day}")
                with col2:
                    trigger = st.text_input(f"Главный триггер", key=f"trigger_{day}")
                    alternative = st.text_input(f"Альтернатива", key=f"alt_{day}")
    
    def planning_section(self):
        """Раздел планирования"""
        st.markdown('<div class="section-header"><h2>🎯 Планирование и цели</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📅 Недельное планирование", "🎯 Ежедневный фокус", "📝 Анализ результатов"])
        
        with tab1:
            self._weekly_planning()
        
        with tab2:
            self._daily_focus()
        
        with tab3:
            self._results_analysis()
    
    def _weekly_planning(self):
        """Недельное планирование"""
        st.subheader("📅 План на неделю")
        
        week_start = st.date_input("Начало недели", 
                                 date.today() - timedelta(days=date.today().weekday()))
        
        main_goal = st.text_input("🎯 Главная цель недели", placeholder="Что самое важное нужно достичь на этой неделе?")
        
        st.write("**✅ Ключевые результаты:**")
        key_results = []
        for i in range(3):
            result = st.text_input(f"Результат {i+1}", key=f"result_{i}")
            if result:
                key_results.append(result)
        
        st.divider()
        st.write("**📊 Распределение по дням:**")
        
        days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        
        for day in days:
            with st.expander(f"{day}"):
                st.text_input(f"🌅 Утро (3 часа)", placeholder="Глубокая работа, самые важные задачи", key=f"morning_{day}")
                st.text_input(f"🌞 День (4 часа)", placeholder="Встречи, коммуникация, средние задачи", key=f"day_{day}")
                st.text_input(f"🌙 Вечер (2 часа)", placeholder="Восстановление, обучение, планирование", key=f"evening_{day}")
        
        if st.button("💾 Сохранить недельный план"):
            weekly_plan = {
                'week_start': week_start.isoformat(),
                'main_goal': main_goal,
                'key_results': key_results,
                'created_date': date.today().isoformat()
            }
            st.session_state.weekly_plans.append(weekly_plan)
            st.success("Недельный план сохранен!")
    
    def _daily_focus(self):
        """Ежедневный фокус"""
        st.subheader("🎯 Фокус на сегодня")
        
        today = date.today().isoformat()
        
        most_important = st.text_input("⭐ Самое важное дело сегодня", 
                                     placeholder="Что сделает день успешным?")
        
        why_important = st.text_area("💭 Почему это важно?",
                                   placeholder="Как это приблизит к целям?")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**📋 Дополнительные задачи:**")
            task1 = st.text_input("Задача 1", key="extra_1")
            task2 = st.text_input("Задача 2", key="extra_2")
        
        with col2:
            st.write("**🛡️ Защита фокуса:**")
            obstacles = st.text_input("Что может помешать?")
            protection = st.text_input("Как защищу фокус?")
        
        deep_work_time = st.time_input("⏰ Время глубокой работы", datetime.time(9, 0))
        
        promise = st.text_input("🤝 Обещание себе на сегодня",
                              placeholder="Например: Буду работать без соцсетей до обеда")
        
        if st.button("🎯 Установить фокус на день"):
            st.success("Дневной фокус установлен! Удачи в продуктивной работе!")
            st.balloons()
    
    def _results_analysis(self):
        """Анализ результатов"""
        st.subheader("📊 Анализ недельных результатов")
        
        if not st.session_state.weekly_plans:
            st.info("Создайте недельные планы для анализа результатов")
            return
        
        # Выбор недели для анализа
        week_options = [f"Неделя {i+1} - {plan['week_start']}" for i, plan in enumerate(st.session_state.weekly_plans)]
        selected_week = st.selectbox("Выберите неделю для анализа", week_options)
        
        if selected_week:
            week_index = week_options.index(selected_week)
            plan = st.session_state.weekly_plans[week_index]
            
            st.write(f"**🎯 Главная цель:** {plan.get('main_goal', 'Не указана')}")
            
            st.write("**✅ Ключевые результаты:**")
            for i, result in enumerate(plan.get('key_results', [])):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(result)
                with col2:
                    completion = st.selectbox(f"Выполнение", ["0%", "25%", "50%", "75%", "100%"], key=f"comp_{i}")
                with col3:
                    st.text_input("Примечания", key=f"notes_{i}")
            
            lessons = st.text_area("📚 Главные уроки недели",
                                 placeholder="Что узнали нового? Что можно улучшить?")
            
            if st.button("💾 Сохранить анализ"):
                st.success("Анализ недели сохранен!")
    
    def journals_section(self):
        """Раздел дневников"""
        st.markdown('<div class="section-header"><h2>📝 Дневники и рефлексия</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["🔄 Еженедельная трансформация", "🔥 Дневник одержимости", "🤖 Партнерство с AI"])
        
        with tab1:
            self._transformation_journal()
        
        with tab2:
            self._obsession_journal()
        
        with tab3:
            self._ai_partnership_journal()
    
    def _transformation_journal(self):
        """Дневник трансформации"""
        st.subheader("🔄 Еженедельные размышления")
        
        week_number = st.number_input("Номер недели", 1, 52, 1)
        
        achievement = st.text_area("🏆 Главное достижение недели",
                                 placeholder="Что самое значительное удалось сделать?")
        
        mistake = st.text_area("💡 Главная ошибка или вызов",
                             placeholder="Что пошло не так? Что было сложным?")
        
        lesson = st.text_area("📚 Урок из ошибки",
                            placeholder="Чему это научило? Как избежать в будущем?")
        
        st.write("**🙏 Три благодарности:**")
        gratitude1 = st.text_input("1.", placeholder="За что благодарен сегодня?")
        gratitude2 = st.text_input("2.", placeholder="Кому благодарен?") 
        gratitude3 = st.text_input("3.", placeholder="За что в себе благодарен?")
        
        helped = st.text_area("🤝 Кому помог на этой неделе?",
                            placeholder="Какую пользу принес другим?")
        
        created = st.text_area("🎨 Что создал (не потребил)?",
                             placeholder="Какие идеи, проекты, контент создал?")
        
        insights = st.text_area("💡 Главный инсайт недели",
                              placeholder="Какое важное осознание пришло?")
        
        next_week_plan = st.text_area("📅 План на следующую неделю",
                                    placeholder="Что важно сделать на следующей неделе?")
        
        promise = st.text_input("🤝 Обещание себе",
                              placeholder="Какое обещание даете себе на следующую неделю?")
        
        if st.button("💾 Сохранить недельный дневник"):
            journal_entry = {
                'week': week_number,
                'achievement': achievement,
                'mistake': mistake,
                'lesson': lesson,
                'gratitude': [gratitude1, gratitude2, gratitude3],
                'helped': helped,
                'created': created,
                'insights': insights,
                'next_week_plan': next_week_plan,
                'promise': promise,
                'date': date.today().isoformat()
            }
            st.session_state.journal_entries.append(journal_entry)
            st.success("Еженедельный дневник сохранен!")
    
    def _obsession_journal(self):
        """Дневник одержимости"""
        st.subheader("🔥 Дневник здоровой одержимости")
        
        st.info("""
        Используйте этот дневник, когда нашли проект или цель, которая вас по-настоящему увлекла.
        Отслеживайте прогресс и следите за балансом.
        """)
        
        project = st.text_input("🎯 Проект/Цель", placeholder="Над чем работаете с одержимостью?")
        
        why_important = st.text_area("💭 Почему это важно для вас?",
                                   placeholder="Какой глубокий смысл в этой работе?")
        
        col1, col2 = st.columns(2)
        
        with col1:
            hours = st.number_input("⏱️ Часов работы сегодня", 0, 24, 2)
            flow_state = st.slider("🌀 Состояние потока (1-10)", 1, 10, 7)
        
        with col2:
            progress = st.text_area("📈 Прогресс", placeholder="Что конкретно сделано?")
            obstacles = st.text_area("🛑 Препятствия", placeholder="Что мешает продвижению?")
        
        how_overcame = st.text_area("💪 Как преодолел препятствия?")
        
        # Сигналы тревоги
        st.write("**🚨 Сигналы тревоги (отметьте, если есть):**")
        col1, col2 = st.columns(2)
        
        with col1:
            ignore_health = st.checkbox("Игнорирую здоровье")
            relationship_issues = st.checkbox("Проблемы в отношениях")
            cant_stop = st.checkbox("Не могу остановиться, даже когда вредно")
        
        with col2:
            fear_driven = st.checkbox("Работаю от страха, а не вдохновения")
            aggression = st.checkbox("Агрессия на попытки отвлечь")
        
        warning_signs = sum([ignore_health, relationship_issues, cant_stop, fear_driven, aggression])
        
        if warning_signs >= 3:
            st.error("⚠️ Внимание! Более 3 сигналов тревоги. Рекомендуется сделать перерыв.")
        
        if st.button("💾 Сохранить запись одержимости"):
            st.success("Запись сохранена! Следите за балансом.")
    
    def _ai_partnership_journal(self):
        """Дневник партнерства с AI"""
        st.subheader("🤖 Партнерство с искусственным интеллектом")
        
        st.info("""
        Отслеживайте использование AI-инструментов. Цель - усилить себя, а не заменить.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            ai_tool = st.selectbox("🛠️ Инструмент AI", 
                                 ["ChatGPT", "Claude", "Midjourney", "Notion AI", "Другой"])
            task = st.text_area("🎯 Задача", placeholder="Какую задачу решали с помощью AI?")
        
        with col2:
            result = st.text_area("📊 Результат", placeholder="Что получилось?")
            enhanced_or_replaced = st.radio("🤔 Вы:", ["Усилили себя", "Заменили себя"])
        
        learned = st.text_area("🎓 Чему научились в процессе?",
                             placeholder="Какие новые навыки или понимание получили?")
        
        if st.button("💾 Сохранить использование AI"):
            ai_entry = {
                'date': date.today().isoformat(),
                'tool': ai_tool,
                'task': task,
                'result': result,
                'type': enhanced_or_replaced,
                'learned': learned
            }
            st.success("Запись об использовании AI сохранена!")
        
        # Статистика использования
        if st.session_state.journal_entries:
            st.write("**📈 Статистика использования AI:**")
            enhanced_count = len([e for e in st.session_state.journal_entries if e.get('type') == 'Усилили себя'])
            replaced_count = len([e for e in st.session_state.journal_entries if e.get('type') == 'Заменили себя'])
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("🎯 Усиление", enhanced_count)
            with col2:
                st.metric("🔄 Замена", replaced_count)
    
    def emergency_section(self):
        """Раздел экстренной помощи"""
        st.markdown('<div class="section-header"><h2>🆘 Экстренная помощь</h2></div>', unsafe_allow_html=True)
        
        situation = st.selectbox("Выберите ситуацию", [
            "💔 Сорвался и пропустил несколько дней",
            "📉 Нет видимых результатов", 
            "🔥 Выгорание и апатия",
            "🚫 Окружение саботирует прогресс",
            "🎯 Потерял смысл и мотивацию"
        ])
        
        if situation == "💔 Сорвался и пропустил несколько дней":
            self._recovery_protocol()
        elif situation == "📉 Нет видимых результатов":
            self._no_results_protocol()
        elif situation == "🔥 Выгорание и апатия":
            self._burnout_protocol()
    
    def _recovery_protocol(self):
        """Протокол восстановления после срыва"""
        st.subheader("💔 Восстановление после срыва")
        
        st.write("""
        **❌ НЕ ДЕЛАЙ:**
        - ✗ Не занимайся самобичеванием ("я безвольный")
        - ✗ Не жди понедельника ("начну с чистого листа")  
        - ✗ Не усложняй систему ("теперь буду делать вдвое больше")
        
        **✅ ДЕЛАЙ:**
        - ✔ Прости себя (это нормально)
        - ✔ Начни прямо сейчас (микро-версия привычки)
        - ✔ Упрости на время (лучше 10% каждый день, чем 100% раз в неделю)
        """)
        
        st.divider()
        
        st.write("**🔄 Формула восстановления:**")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.write("**1. Признай**")
            st.write("Без драмы, просто констатация")
        
        with col2:
            st.write("**2. Пойми причину**")
            st.write("Усталость? Стресс? Отсутствие системы?")
        
        with col3:
            st.write("**3. Скорректируй**")
            st.write("Что изменить, чтобы не повторилось?")
        
        with col4:
            st.write("**4. Действуй**")
            st.write("Одна микро-привычка прямо сейчас")
        
        reason = st.text_area("📝 Почему сорвались?", placeholder="Была усталость, стресс на работе, не было плана...")
        correction = st.text_area("🛠️ Как скорректируете подход?", placeholder="Добавлю утренний ритуал, уменьшу нагрузку...")
        immediate_action = st.text_input("🎯 Первое действие прямо сейчас", placeholder="Сделаю 5 отжиманий, прочитаю 1 страницу...")
        
        if st.button("🔄 Начать восстановление"):
            st.success("Восстановление начато! Помните: путь не линейный, главное - продолжать.")
            st.balloons()
    
    def _no_results_protocol(self):
        """Протокол при отсутствии результатов"""
        st.subheader("📉 Нет видимых результатов")
        
        st.write("**🔍 Проверьте 5 точек:**")
        
        checkpoints = {
            "1. ⏱️ Время": "Достаточно ли времени прошло? Привычка формируется 66 дней.",
            "2. 🎯 Направление": "Делаете ли правильные вещи? Действия ведут к цели?",
            "3. 💪 Интенсивность": "Достаточно ли глубоко работаете? Качественные часы или фон?",
            "4. 📊 Отслеживание": "Замечаете ли небольшие улучшения? Сравните с собой 3 месяца назад.",
            "5. 🚫 Самосаботаж": "Нет ли подсознательного сопротивления? Страха успеха?"
        }
        
        for checkpoint, description in checkpoints.items():
            with st.expander(checkpoint):
                st.write(description)
                if st.checkbox(f"Проверил: {checkpoint.split('. ')[1]}", key=f"check_{checkpoint}"):
                    st.success("✅ Проверено")
        
        if st.button("🎯 Получить персонализированные рекомендации"):
            st.info("""
            **Рекомендации:**
            - Сфокусируйтесь на одной ключевой привычке
            - Увеличьте время глубокой работы на 25%
            - Ведите детальный дневник прогресса
            - Найдите ментора или партнера по accountability
            """)
    
    def _burnout_protocol(self):
        """Протокол при выгорании"""
        st.subheader("🔥 Восстановление после выгорания")
        
        st.warning("""
        **Это нормально.** Даже самые продуктивные люди выгорают. 
        Разница в том, как они восстанавливаются.
        """)
        
        tab1, tab2, tab3 = st.tabs(["🚨 Первые 48 часов", "🔄 Неделя 1-2", "🎯 Возвращение"])
        
        with tab1:
            st.write("**🚨 НЕМЕДЛЕННЫЕ ДЕЙСТВИЯ:**")
            st.write("1. **Полная остановка** - 2 дня абсолютного отдыха")
            st.write("2. **Базовые потребности** - сон 9+ часов, питание, движение")
            st.write("3. **Цифровой детокс** - удали соцсети, оставь только звонки")
            
            if st.button("🛑 Активировать режим восстановления"):
                st.success("Режим восстановления активирован! Дайте себе время.")
        
        with tab2:
            st.write("**🔄 ВОССТАНОВЛЕНИЕ:**")
            st.write("- **Минимальная система** - 20% от обычной нагрузки")
            st.write("- **Переоценка** - честный разговор с собой о целях")
            st.write("- **Корректировка** - измените либо цель, либо систему")
            
            current_load = st.slider("Текущая нагрузка (% от обычной)", 0, 100, 20)
            st.progress(current_load/100)
        
        with tab3:
            st.write("**🎯 ВОЗВРАЩЕНИЕ:**")
            st.write("- **Постепенное усиление** - +10% нагрузки каждую неделю")
            st.write("- **Новые правила** - защита от повторного выгорания")
            st.write("- **Баланс** - работа/отдых = 80/20")
            
            protection_measures = st.multiselect(
                "Меры защиты от выгорания:",
                ["1 день в неделю без системы", "1 час в день на хобби", "Выходной в месяц детокс", "Регулярные чекапы"]
            )
            
            st.write(f"Выбрано мер защиты: {len(protection_measures)}")
    
    def settings_section(self):
        """Настройки приложения"""
        st.markdown('<div class="section-header"><h2>⚙️ Настройки и профиль</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["👤 Профиль", "🎯 Цели", "📊 Данные"])
        
        with tab1:
            self._user_profile()
        
        with tab2:
            self._goals_settings()
        
        with tab3:
            self._data_management()
    
    def _user_profile(self):
        """Настройки профиля пользователя"""
        st.subheader("👤 Личный профиль")
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Имя", value=st.session_state.user_profile.get('name', ''))
            email = st.text_input("Email (опционально)")
            timezone = st.selectbox("Часовой пояс", ["UTC+3 (Москва)", "UTC+2 (Киев)", "UTC+5 (Екатеринбург)"])
        
        with col2:
            wake_time = st.time_input("Обычное время пробуждения", datetime.time(7, 0))
            sleep_time = st.time_input("Обычное время отхода ко сну", datetime.time(23, 0))
            productivity_style = st.selectbox("Стиль продуктивности", ["Утренний жавороночек", "Ночная сова", "Равномерный"])
        
        st.session_state.user_profile['name'] = name
        
        if st.button("💾 Сохранить профиль"):
            st.success("Профиль сохранен!")
    
    def _goals_settings(self):
        """Настройки целей"""
        st.subheader("🎯 Жизненные цели и ценности")
        
        st.write("**🌟 Главные цели на год:**")
        yearly_goals = []
        for i in range(3):
            goal = st.text_input(f"Цель {i+1}", key=f"year_goal_{i}",
                               placeholder="Например: Освоить новый навык, улучшить здоровье...")
            if goal:
                yearly_goals.append(goal)
        
        st.write("**💎 Ключевые ценности:**")
        values = st.multiselect(
            "Выберите 3-5 ключевых ценностей:",
            ["Здоровье", "Семья", "Развитие", "Свобода", "Творчество", "Стабильность", "Приключения", "Служение", "Успех", "Баланс"]
        )
        
        st.session_state.user_profile['goals'] = yearly_goals
        st.session_state.user_profile['values'] = values
        
        if st.button("💾 Сохранить цели и ценности"):
            st.success("Цели и ценности сохранены!")
    
    def _data_management(self):
        """Управление данными"""
        st.subheader("📊 Управление данными")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**📥 Экспорт данных**")
            if st.button("📄 Экспорт в CSV"):
                # Создаем датафреймы для экспорта
                habits_df = pd.DataFrame(st.session_state.habits)
                energy_df = pd.DataFrame(st.session_state.energy_data)
                
                # Создаем Excel файл с несколькими листами
                with pd.ExcelWriter('rise_system_data.xlsx') as writer:
                    if not habits_df.empty:
                        habits_df.to_excel(writer, sheet_name='Привычки', index=False)
                    if not energy_df.empty:
                        energy_df.to_excel(writer, sheet_name='Энергия', index=False)
                
                with open('rise_system_data.xlsx', 'rb') as f:
                    st.download_button(
                        label="📥 Скачать Excel файл",
                        data=f,
                        file_name="rise_system_data.xlsx",
                        mime="application/vnd.ms-excel"
                    )
        
        with col2:
            st.write("**🔄 Сброс данных**")
            st.warning("Осторожно! Это действие нельзя отменить.")
            
            if st.button("🗑️ Сбросить все данные", type="secondary"):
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
            
            selected_section = st.radio("Навигация", list(sections.keys()))
            
            st.divider()
            
            # Быстрая статистика в сайдбаре
            st.write("**📈 Быстрая статистика:**")
            total_habits = len(st.session_state.habits)
            active_streaks = sum(habit.get('streak', 0) for habit in st.session_state.habits)
            
            st.write(f"Привычки: **{total_habits}**")
            st.write(f"Активные стрики: **{active_streaks}**")
            
            if st.session_state.energy_data:
                today_energy = st.session_state.energy_data[-1].get('overall', 0)
                st.write(f"Энергия сегодня: **{today_energy}/10**")
            
            st.divider()
            
            # Информация о системе
            st.write("**ℹ️ О системе RISE:**")
            st.caption("Операционная система для персональной трансформации и продуктивности")
        
        # Отображение выбранного раздела
        if 'current_section' in st.session_state:
            sections[st.session_state.current_section]()
            # Очищаем временное состояние после использования
            del st.session_state.current_section
        else:
            sections[selected_section]()

# Запуск приложения
if __name__ == "__main__":
    app = RISEApp()
    app.run()
