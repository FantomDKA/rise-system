import streamlit as st
import pandas as pd
import datetime
from datetime import date, timedelta
import json
import plotly.express as px
import plotly.graph_objects as go

# Настройка страницы
st.set_page_config(
    page_title="RISE System 2.0 🚀",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Стили CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #FF4B4B;
        text-align: center;
        margin-bottom: 1rem;
    }
    .section-header {
        border-bottom: 2px solid #FF4B4B;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
        color: #FF4B4B;
    }
    .metric-card {
        background-color: #262730;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #FF4B4B;
        margin: 0.5rem 0;
    }
    .habit-card {
        background-color: #1E1E1E;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #00D4AA;
    }
    .challenge-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

class RISEApp:
    def __init__(self):
        self.init_session_state()
    
    def init_session_state(self):
        """Инициализация всех данных приложения"""
        defaults = {
            'current_section': '📊 Дашборд',
            'user_profile': {
                'name': '',
                'version': '1.0',  # Человек 1.0 или 2.0
                'goals': [],
                'values': []
            },
            'diagnostics': {
                'checklist': {},
                'time_audit': []
            },
            'habits': [],
            'energy_data': [],
            'focus_sessions': [],
            'progress_data': [],
            'challenges': {
                'ai_detox': [],
                'phantom_limb': [],
                '7_nights': [],
                'anti_mediocrity': []
            },
            'journals': {
                'transformation': [],
                'obsession': [],
                'ai_partnership': []
            },
            'templates': {
                'weekly_plans': [],
                'daily_focus': [],
                'failure_analysis': [],
                'ethics_checkpoint': []
            }
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def dashboard_section(self):
        """Главная панель управления"""
        st.markdown('<div class="main-header">🚀 RISE System 2.0</div>', unsafe_allow_html=True)
        st.markdown("**Операционная система трансформации Человека 2.0**")
        
        # Быстрая статистика
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_habits = len(st.session_state.habits)
            active_streaks = sum(habit.get('streak', 0) for habit in st.session_state.habits)
            st.metric("💪 Привычки", total_habits, f"Стрик: {active_streaks}")
        
        with col2:
            completed_challenges = sum(len(data) for data in st.session_state.challenges.values())
            st.metric("⚡ Челенджи", completed_challenges)
        
        with col3:
            journal_entries = sum(len(data) for data in st.session_state.journals.values())
            st.metric("📝 Записи", journal_entries)
        
        with col4:
            version = st.session_state.user_profile.get('version', '1.0')
            st.metric("🎯 Версия", f"Человек {version}")
        
        # Быстрые действия
        st.markdown("### 🎯 Быстрые действия")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("🔍 Диагностика", use_container_width=True):
                st.session_state.current_section = "🔍 Диагностика"
                st.rerun()
        
        with col2:
            if st.button("💪 Привычки", use_container_width=True):
                st.session_state.current_section = "📈 Трекеры"
                st.rerun()
        
        with col3:
            if st.button("⚡ Челендж", use_container_width=True):
                st.session_state.current_section = "⚡ Челенджи"
                st.rerun()
        
        with col4:
            if st.button("📝 Дневник", use_container_width=True):
                st.session_state.current_section = "📝 Дневники"
                st.rerun()
        
        # Прогресс трансформации
        st.markdown("### 📊 Прогресс трансформации")
        col1, col2 = st.columns(2)
        
        with col1:
            # График привычек
            if st.session_state.habits:
                habit_names = [habit['name'] for habit in st.session_state.habits]
                habit_streaks = [habit.get('streak', 0) for habit in st.session_state.habits]
                
                fig = px.bar(
                    x=habit_streaks,
                    y=habit_names,
                    orientation='h',
                    title="Прогресс привычек",
                    labels={'x': 'Дней подряд', 'y': ''}
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("🎯 Добавьте первую привычку")
        
        with col2:
            # Энергия
            if st.session_state.energy_data:
                dates = [entry['date'] for entry in st.session_state.energy_data[-7:]]
                energy_levels = [entry['overall'] for entry in st.session_state.energy_data[-7:]]
                
                fig = px.line(
                    x=dates, y=energy_levels,
                    title="Энергия за 7 дней",
                    markers=True
                )
                fig.update_layout(yaxis_range=[0, 10])
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("⚡ Заполните трекер энергии")
    
    def diagnostics_section(self):
        """Раздел диагностики"""
        st.markdown('<div class="section-header"><h2>🔍 Диагностика Человека 2.0</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["📋 Чек-лист версии", "⏱️ Аудит времени"])
        
        with tab1:
            self._diagnostics_checklist()
        
        with tab2:
            self._time_audit()
    
    def _diagnostics_checklist(self):
        """Чек-лист диагностики по версии из PDF"""
        st.subheader("Человек 1.0 или 2.0?")
        st.write("Отметь утверждения, которые описывают тебя прямо сейчас:")
        
        categories = {
            "🧠 Осознанность": [
                "Я проверяю телефон сразу после пробуждения",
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
                "Не знаю, чего по-настоящему хочу от жизни",
                "Работаю/учусь без внутреннего огня",
                "Не могу объяснить, зачем делаю то, что делаю",
                "Чувствую, что жизнь проходит мимо",
                "Завидую чужим успехам вместо радости за них"
            ],
            "📱 Технологии": [
                "Провожу в соцсетях больше 2 часов в день",
                "Использую AI только для развлечения или копипаста",
                "Не контролирую время в телефоне",
                "Засыпаю и просыпаюсь с телефоном в руке", 
                "Чувствую тревогу, если телефона нет рядом"
            ],
            "🌍 Влияние": [
                "Потребляю контента больше, чем создаю",
                "Не делюсь знаниями с другими",
                "Не помогаю людям решать проблемы",
                "Живу только для себя",
                "Не чувствую, что моя жизнь имеет значение"
            ]
        }
        
        scores = {}
        total_score = 0
        
        for category, statements in categories.items():
            st.write(f"**{category}**")
            score = 0
            for i, statement in enumerate(statements):
                if st.checkbox(statement, key=f"check_{category}_{i}"):
                    score += 1
            scores[category] = score
            total_score += score
            st.progress(score/5, text=f"Результат: {score}/5")
            st.divider()
        
        # Определение версии
        if total_score <= 5:
            version = "2.0"
            message = "🎉 Ты уже на пути к Человеку 2.0. Продолжай усиливать систему."
            color = "green"
        elif total_score <= 12:
            version = "1.5" 
            message = "⚡ Ты в переходной зоне. Сосредоточься на дисциплине."
            color = "blue"
        elif total_score <= 18:
            version = "1.0"
            message = "🎯 Ты Человек 1.0 с проблесками пробуждения. Начни с цифрового детокса."
            color = "orange"
        else:
            version = "1.0"
            message = "🚨 Ты глубоко в матрице. Начни с 48-часового AI-детокса."
            color = "red"
        
        st.session_state.user_profile['version'] = version
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Общий счёт", f"{total_score}/25")
        with col2:
            st.metric("Твоя версия", f"Человек {version}")
        
        st.info(message)
    
    def _time_audit(self):
        """Аудит времени"""
        st.subheader("⏱️ Аудит времени: 'Куда уходит жизнь?'")
        
        st.write("**Заполни таблицу за один обычный день:**")
        
        # Упрощенный аудит времени
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Высокоценная деятельность**")
            st.write("Работа над целями, глубокое обучение, творчество")
            high_value = st.slider("Часы", 0, 24, 4, key="high_value")
        
        with col2:
            st.write("**Необходимая деятельность**") 
            st.write("Быт, коммуникация, восстановление")
            necessary = st.slider("Часы", 0, 24, 8, key="necessary")
        
        with col3:
            st.write("**Пустая деятельность**")
            st.write("Бесцельный скролл, бессмысленное потребление")
            empty = st.slider("Часы", 0, 24, 3, key="empty")
        
        total = high_value + necessary + empty
        
        if total > 24:
            st.error(f"Сумма часов превышает 24! ({total}h)")
        else:
            st.success(f"Осталось часов: {24 - total}")
        
        # Визуализация
        categories = ['Высокоценная', 'Необходимая', 'Пустая']
        hours = [high_value, necessary, empty]
        
        fig = px.pie(values=hours, names=categories, title="Распределение времени")
        st.plotly_chart(fig, use_container_width=True)
        
        if st.button("💾 Сохранить аудит"):
            audit_entry = {
                'date': date.today().isoformat(),
                'high_value': high_value,
                'necessary': necessary,
                'empty': empty
            }
            st.session_state.diagnostics['time_audit'].append(audit_entry)
            st.success("Аудит времени сохранен!")
    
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
        """Трекер привычек - Ежедневная архитектура"""
        st.subheader("💪 Ежедневная архитектура")
        
        # Добавление привычки
        col1, col2 = st.columns([3, 1])
        with col1:
            new_habit = st.text_input("Новая привычка", placeholder="Утренний ритуал 30 мин")
        with col2:
            if st.button("Добавить") and new_habit:
                st.session_state.habits.append({
                    'name': new_habit,
                    'streak': 0,
                    'created': date.today().isoformat(),
                    'history': []
                })
                st.success("Привычка добавлена!")
                st.rerun()
        
        # Список привычек
        today = date.today().isoformat()
        
        for i, habit in enumerate(st.session_state.habits):
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.write(f"**{habit['name']}**")
                    st.write(f"Стрик: {habit['streak']} дней")
                
                with col2:
                    if st.button("✅", key=f"done_{i}"):
                        if today not in habit['history']:
                            habit['streak'] += 1
                            habit['history'].append(today)
                            st.success("Привычка выполнена!")
                            st.rerun()
                
                with col3:
                    if st.button("❌", key=f"miss_{i}"):
                        habit['streak'] = 0
                        st.warning("Стрик сброшен")
                        st.rerun()
                
                with col4:
                    if st.button("🗑️", key=f"del_{i}"):
                        st.session_state.habits.pop(i)
                        st.rerun()
                
                st.divider()
    
    def _energy_tracker(self):
        """Трекер энергии - Три столпа"""
        st.subheader("⚡ Три столпа энергии")
        
        today = date.today().isoformat()
        
        # Проверка на сегодня
        today_entry = next((e for e in st.session_state.energy_data if e['date'] == today), None)
        
        if today_entry:
            st.success("Энергия на сегодня заполнена!")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("💪 Физическая", f"{today_entry['physical']}/10")
            col2.metric("🧠 Ментальная", f"{today_entry['mental']}/10")
            col3.metric("😊 Эмоциональная", f"{today_entry['emotional']}/10")
            col4.metric("🌀 Общая", f"{today_entry['overall']}/10")
            
            if st.button("Редактировать"):
                st.session_state.energy_data = [e for e in st.session_state.energy_data if e['date'] != today]
                st.rerun()
            return
        
        # Форма заполнения
        col1, col2, col3 = st.columns(3)
        
        with col1:
            physical = st.slider("💪 Физическая энергия", 1, 10, 5)
        
        with col2:
            mental = st.slider("🧠 Ментальная энергия", 1, 10, 5)
        
        with col3:
            emotional = st.slider("😊 Эмоциональная энергия", 1, 10, 5)
        
        overall = (physical + mental + emotional) / 3
        
        st.metric("🌀 Общий уровень энергии", f"{overall:.1f}/10")
        
        factors = st.text_area("Что влияло на энергию?")
        
        if st.button("💾 Сохранить энергию"):
            entry = {
                'date': today,
                'physical': physical,
                'mental': mental,
                'emotional': emotional,
                'overall': round(overall, 1),
                'factors': factors
            }
            st.session_state.energy_data.append(entry)
            st.success("Энергия сохранена!")
            st.rerun()
    
    def _focus_tracker(self):
        """Трекер фокуса - Глубокая работа"""
        st.subheader("🎯 Глубокая работа")
        
        with st.form("focus_form"):
            task = st.text_input("Задача")
            col1, col2 = st.columns(2)
            with col1:
                start = st.time_input("Начало", datetime.time(9, 0))
            with col2:
                end = st.time_input("Окончание", datetime.time(11, 0))
            
            duration = (datetime.datetime.combine(date.today(), end) - 
                       datetime.datetime.combine(date.today(), start)).seconds // 60
            
            distractions = st.number_input("Отвлечения", 0, 50, 0)
            quality = st.slider("Качество", 1, 10, 7)
            
            if st.form_submit_button("💾 Сохранить сессию"):
                session = {
                    'date': date.today().isoformat(),
                    'task': task,
                    'duration': duration,
                    'distractions': distractions,
                    'quality': quality
                }
                st.session_state.focus_sessions.append(session)
                st.success("Сессия сохранена!")
    
    def _progress_tracker(self):
        """Трекер прогресса - 1% в день"""
        st.subheader("📊 1% в день")
        
        goal = st.text_input("Цель на месяц")
        daily_win = st.text_area("Сегодняшняя победа")
        improvement = st.text_area("Как стал на 1% лучше?")
        
        if st.button("💾 Сохранить прогресс"):
            entry = {
                'date': date.today().isoformat(),
                'goal': goal,
                'daily_win': daily_win,
                'improvement': improvement
            }
            st.session_state.progress_data.append(entry)
            st.success("Прогресс сохранен!")
    
    def challenges_section(self):
        """Раздел челленджей"""
        st.markdown('<div class="section-header"><h2>⚡ Челенджи трансформации</h2></div>', unsafe_allow_html=True)
        
        challenge = st.selectbox("Выберите челлендж", [
            "🤖 AI-Детокс 48 часов",
            "📱 Фантомная конечность (7 дней)",
            "🌙 7 Ночей Маньяка", 
            "🎨 Антипосредственность (21 день)"
        ])
        
        if challenge == "🤖 AI-Детокс 48 часов":
            self._ai_detox_challenge()
        elif challenge == "📱 Фантомная конечность (7 дней)":
            self._phantom_limb_challenge()
        elif challenge == "🌙 7 Ночей Маньяка":
            self._seven_nights_challenge()
        else:
            self._anti_mediocrity_challenge()
    
    def _ai_detox_challenge(self):
        """AI-Детокс 48 часов"""
        st.markdown('<div class="challenge-card">', unsafe_allow_html=True)
        st.subheader("🤖 AI-Детокс 48 часов")
        st.write("**Цель:** Вернуть контроль над вниманием")
        st.markdown('</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("**✅ Разрешено:**")
            st.write("- Голосовые звонки")
            st.write("- SMS/мессенджеры (срочное)")
            st.write("- Офлайн-работа")
        
        with col2:
            st.write("**❌ Запрещено:**")
            st.write("- AI-помощники (ChatGPT, Siri)")
            st.write("- Соцсети")
            st.write("- Рекомендательные алгоритмы")
        
        # Трекер детокса
        st.subheader("📊 Трекер детокса")
        
        with st.form("ai_detox_form"):
            day = st.selectbox("День", [1, 2])
            period = st.selectbox("Период", ["Утро (06:00-12:00)", "День (12:00-18:00)", "Вечер (18:00-00:00)"])
            
            phone_reaches = st.number_input("Раз потянулся к телефону", 0, 100, 0)
            feelings = st.text_input("Что чувствовал")
            activities = st.text_area("Чем занимался вместо телефона")
            
            if st.form_submit_button("💾 Сохранить"):
                st.success("Данные детокса сохранены!")
    
    def _phantom_limb_challenge(self):
        """Фантомная конечность 7 дней"""
        st.subheader("📱 Фантомная конечность")
        st.write("**Цель:** Разорвать зависимость от смартфона")
        
        day = st.slider("День челленджа", 1, 7, 1)
        
        if day <= 2:
            st.info("**Дни 1-2: ДИАГНОСТИКА** - Наблюдай за использованием")
        elif day <= 4:
            st.info("**Дни 3-4: МИКРО-ОТКЛЮЧЕНИЕ** - Телефон из спальни, первый час без гаджетов")
        else:
            st.info("**Дни 5-7: ОСОЗНАННОЕ ИСПОЛЬЗОВАНИЕ** - Спрашивай 'Зачем?' перед использованием")
        
        screen_time = st.number_input("Время в телефоне (часы)", 0.0, 24.0, 2.0)
        unlocks = st.number_input("Количество разблокировок", 0, 200, 50)
        trigger = st.text_input("Главный триггер")
        alternative = st.text_input("Альтернатива")
        
        if st.button("💾 Сохранить день"):
            st.success("Прогресс челленджа сохранен!")
    
    def _seven_nights_challenge(self):
        """7 Ночей Маньяка"""
        st.warning("⚠️ ИНТЕНСИВНЫЙ ЧЕЛЛЕНДЖ! Не делай при проблемах со здоровьем!")
        
        st.subheader("🌙 7 Ночей Маньяка")
        st.write("**Цель:** Испытать состояние здоровой одержимости")
        
        night = st.slider("Ночь", 1, 7, 1)
        work_hours = st.slider("Время работы (20:00 - ...)", 20, 26, 24)
        energy = st.slider("Уровень энергии", 1, 10, 7)
        progress = st.text_area("Что сделано")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.checkbox("Работал от вдохновения")
        with col2:
            st.checkbox("Чувствовал поток")
        with col3:
            st.checkbox("Результат стоил усилий")
        
        if st.button("💾 Сохранить ночь"):
            st.success("Ночь маньяка сохранена!")
    
    def _anti_mediocrity_challenge(self):
        """Антипосредственность 21 день"""
        st.subheader("🎨 Антипосредственность")
        st.write("**Цель:** От потребления к созиданию")
        
        week = st.radio("Неделя", [1, 2, 3])
        
        if week == 1:
            st.info("**Неделя 1: ДЕТОКС ОТ КОНТЕНТА** - Лимит 30 мин соцсетей в день")
        elif week == 2:
            st.info("**Неделя 2: МИКРО-СОЗДАНИЕ** - Создавай что-то своё каждый день")
        else:
            st.info("**Неделя 3: ПРОЯВЛЕНИЕ В МИРЕ** - Делись творчеством с другими")
        
        consumed = st.number_input("Потреблено контента (мин)", 0, 480, 120)
        created = st.text_area("Что создал сегодня")
        reaction = st.text_input("Реакция мира")
        
        if st.button("💾 Сохранить день"):
            st.success("Творческий день сохранен!")
    
    def journals_section(self):
        """Раздел дневников"""
        st.markdown('<div class="section-header"><h2>📝 Дневники трансформации</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["🔄 Трансформация", "🔥 Одержимость", "🤖 AI-Партнерство"])
        
        with tab1:
            self._transformation_journal()
        
        with tab2:
            self._obsession_journal()
        
        with tab3:
            self._ai_partnership_journal()
    
    def _transformation_journal(self):
        """Дневник трансформации"""
        st.subheader("🔄 Еженедельная трансформация")
        
        with st.form("transformation_form"):
            week = st.number_input("Номер недели", 1, 52, 1)
            
            achievement = st.text_area("Главное достижение недели")
            mistake = st.text_area("Главная ошибка")
            lesson = st.text_area("Урок из ошибки")
            
            st.write("**Три благодарности:**")
            gratitude1 = st.text_input("1.")
            gratitude2 = st.text_input("2.")
            gratitude3 = st.text_input("3.")
            
            helped = st.text_area("Кому помог на этой неделе?")
            created = st.text_area("Что создал (не потребил)?")
            insight = st.text_area("Главный инсайт")
            
            if st.form_submit_button("💾 Сохранить дневник"):
                entry = {
                    'week': week,
                    'achievement': achievement,
                    'mistake': mistake,
                    'lesson': lesson,
                    'gratitude': [gratitude1, gratitude2, gratitude3],
                    'helped': helped,
                    'created': created,
                    'insight': insight,
                    'date': date.today().isoformat()
                }
                st.session_state.journals['transformation'].append(entry)
                st.success("Дневник трансформации сохранен!")
    
    def _obsession_journal(self):
        """Дневник одержимости"""
        st.subheader("🔥 Дневник здоровой одержимости")
        
        project = st.text_input("Проект/Цель")
        importance = st.text_area("Почему это важно для меня?")
        
        hours = st.number_input("Часов работы", 0, 24, 2)
        flow = st.slider("Состояние потока", 1, 10, 7)
        progress = st.text_area("Прогресс")
        
        # Сигналы тревоги
        st.write("**🚨 Сигналы тревоги:**")
        col1, col2 = st.columns(2)
        with col1:
            ignore_health = st.checkbox("Игнорирую здоровье")
            relationship_issues = st.checkbox("Проблемы в отношениях")
        with col2:
            cant_stop = st.checkbox("Не могу остановиться")
            fear_driven = st.checkbox("Работаю от страха")
        
        if st.button("💾 Сохранить запись"):
            st.success("Дневник одержимости сохранен!")
    
    def _ai_partnership_journal(self):
        """Дневник AI-Партнерства"""
        st.subheader("🤖 Партнерство с AI")
        
        tool = st.selectbox("Инструмент AI", ["ChatGPT", "Claude", "Midjourney", "Другой"])
        task = st.text_area("Задача")
        result = st.text_area("Результат")
        enhanced = st.radio("Я:", ["Усилил себя", "Заменил себя"])
        
        if st.button("💾 Сохранить использование"):
            entry = {
                'date': date.today().isoformat(),
                'tool': tool,
                'task': task,
                'result': result,
                'enhanced': enhanced
            }
            st.session_state.journals['ai_partnership'].append(entry)
            st.success("Запись AI-партнерства сохранена!")
    
    def planning_section(self):
        """Раздел планирования"""
        st.markdown('<div class="section-header"><h2>🎯 Планирование и шаблоны</h2></div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📅 Недельное планирование", "🎯 Ежедневный фокус", "📊 Анализ провала"])
        
        with tab1:
            self._weekly_planning()
        
        with tab2:
            self._daily_focus()
        
        with tab3:
            self._failure_analysis()
    
    def _weekly_planning(self):
        """Недельное планирование"""
        st.subheader("📅 Недельное планирование")
        
        with st.form("weekly_plan_form"):
            week_start = st.date_input("Начало недели")
            main_goal = st.text_input("Главная цель недели")
            
            st.write("**Три ключевых результата:**")
            result1 = st.text_input("Результат 1")
            result2 = st.text_input("Результат 2") 
            result3 = st.text_input("Результат 3")
            
            if st.form_submit_button("💾 Сохранить план"):
                st.success("Недельный план сохранен!")
    
    def _daily_focus(self):
        """Ежедневный фокус"""
        st.subheader("🎯 Ежедневный фокус")
        
        with st.form("daily_focus_form"):
            most_important = st.text_input("Самое важное дело дня")
            why_important = st.text_area("Почему это важно?")
            
            st.write("**Два дополнительных дела:**")
            task1 = st.text_input("Задача 1")
            task2 = st.text_input("Задача 2")
            
            obstacles = st.text_input("Что может помешать?")
            protection = st.text_input("Как защищу фокус?")
            
            if st.form_submit_button("💾 Сохранить фокус"):
                st.success("Дневной фокус установлен!")
    
    def _failure_analysis(self):
        """Анализ провала"""
        st.subheader("📊 Анализ провала")
        
        with st.form("failure_form"):
            what_happened = st.text_area("Что произошло?")
            expected = st.text_area("Что я ожидал?")
            went_wrong = st.text_area("Что пошло не так?")
            my_role = st.text_area("Моя роль в этом")
            
            if st.form_submit_button("💾 Сохранить анализ"):
                st.success("Анализ провала сохранен!")
    
    def emergency_section(self):
        """Раздел экстренной помощи"""
        st.markdown('<div class="section-header"><h2>🆘 Экстренная помощь</h2></div>', unsafe_allow_html=True)
        
        situation = st.selectbox("Ситуация", [
            "💔 Сорвался и пропустил несколько дней",
            "📉 Нет видимых результатов", 
            "🔥 Выгорание и апатия",
            "🚫 Окружение саботирует",
            "🎯 Потерял смысл"
        ])
        
        if situation == "💔 Сорвался и пропустил несколько дней":
            st.info("""
            **Формула восстановления:**
            1. Признай провал (без драмы)
            2. Найди причину (усталость? стресс?)
            3. Скорректируй подход
            4. Действуй немедленно (микро-привычка)
            """)
        
        elif situation == "🔥 Выгорание и апатия":
            st.info("""
            **Протокол восстановления:**
            - 48 часов: Полная остановка
            - Неделя 1-2: 20% от обычной нагрузки  
            - Неделя 3-4: +10% нагрузки каждую неделю
            """)
        
        immediate_action = st.text_input("Первое действие прямо сейчас")
        if st.button("🔄 Начать восстановление"):
            st.success("Восстановление начато!")
    
    def settings_section(self):
        """Настройки и профиль"""
        st.markdown('<div class="section-header"><h2>⚙️ Настройки и профиль</h2></div>', unsafe_allow_html=True)
        
        # Профиль
        st.subheader("👤 Профиль Человека 2.0")
        
        name = st.text_input("Имя", value=st.session_state.user_profile.get('name', ''))
        version = st.session_state.user_profile.get('version', '1.0')
        
        st.write(f"**Текущая версия:** Человек {version}")
        
        # Ценности
        st.subheader("💎 Мои ценности")
        values = st.multiselect(
            "Выберите ключевые ценности:",
            ["Здоровье", "Развитие", "Свобода", "Творчество", "Служение", "Баланс", "Смелость", "Честность"]
        )
        
        # Данные
        st.subheader("📊 Управление данными")
        
        if st.button("🗑️ Сбросить все данные", type="secondary"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            self.init_session_state()
            st.success("Все данные сброшены!")
            st.rerun()
        
        if st.button("💾 Сохранить профиль"):
            st.session_state.user_profile['name'] = name
            st.session_state.user_profile['values'] = values
            st.success("Профиль сохранен!")
    
    def run(self):
        """Запуск приложения"""
        with st.sidebar:
            st.markdown('<div class="main-header">🚀 RISE 2.0</div>', unsafe_allow_html=True)
            
            # Приветствие
            name = st.session_state.user_profile.get('name', '')
            version = st.session_state.user_profile.get('version', '1.0')
            
            if name:
                st.write(f"Привет, **{name}**! 👋")
            st.write(f"**Версия:** Человек {version}")
            
            st.divider()
            
            # Навигация
            sections = {
                "📊 Дашборд": self.dashboard_section,
                "🔍 Диагностика": self.diagnostics_section,
                "📈 Трекеры": self.trackers_section, 
                "⚡ Челенджи": self.challenges_section,
                "📝 Дневники": self.journals_section,
                "🎯 Планирование": self.planning_section,
                "🆘 Помощь": self.emergency_section,
                "⚙️ Настройки": self.settings_section
            }
            
            selected = st.radio("Навигация", list(sections.keys()), 
                              index=list(sections.keys()).index(st.session_state.current_section))
            
            if selected != st.session_state.current_section:
                st.session_state.current_section = selected
                st.rerun()
            
            st.divider()
            
            # Контакты из PDF
            st.write("**📞 Контакты:**")
            st.write("Telegram: @shakirglobal1")
            st.write("Email: sakirabbasov80@gmail.com")
            
            # Быстрая статистика
            st.write("**📈 Статистика:**")
            st.write(f"Привычки: {len(st.session_state.habits)}")
            st.write(f"Челенджи: {sum(len(data) for data in st.session_state.challenges.values())}")
        
        # Отображение выбранного раздела
        sections[st.session_state.current_section]()

# Запуск приложения
if __name__ == "__main__":
    app = RISEApp()
    app.run()
