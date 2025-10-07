import streamlit as st
import pandas as pd
import datetime
from datetime import date, timedelta
import json
import plotly.express as px

# Настройка страницы
st.set_page_config(
    page_title="RISE System 🚀",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
            'user_profile': {
                'name': '',
                'goals': [],
                'values': []
            },
            'current_section': '📊 Дашборд'
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def trackers_section(self):
        """Раздел трекеров - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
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
        """Трекер привычек - ИСПРАВЛЕННЫЙ"""
        st.subheader("💪 Трекер привычек")
        
        # Добавление новой привычки
        col1, col2 = st.columns([3, 1])
        with col1:
            new_habit = st.text_input(
                "Новая привычка", 
                placeholder="Например: Утренняя зарядка 15 минут", 
                key="new_habit_input_tracker"
            )
        with col2:
            if st.button("Добавить", use_container_width=True, key="add_habit_btn_tracker") and new_habit:
                # Проверяем, что привычка с таким именем еще не существует
                existing_habits = [h['name'].lower() for h in st.session_state.habits]
                if new_habit.lower() not in existing_habits:
                    st.session_state.habits.append({
                        'name': new_habit,
                        'streak': 0,
                        'created_date': date.today().isoformat(),
                        'history': []
                    })
                    st.success(f"Привычка '{new_habit}' добавлена!")
                    st.rerun()
                else:
                    st.error("Привычка с таким названием уже существует!")
        
        st.divider()
        
        # Список привычек
        if not st.session_state.habits:
            st.info("🎯 Добавьте первую привычку для отслеживания")
            return
        
        today = date.today().isoformat()
        
        # Создаем копию списка для безопасной итерации
        habits_to_display = st.session_state.habits.copy()
        
        for i, habit in enumerate(habits_to_display):
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.write(f"**{habit['name']}**")
                if habit['streak'] > 0:
                    st.write(f"🔥 Стрик: {habit['streak']} дней")
                else:
                    st.write("📌 Начните стрик!")
            
            with col2:
                if st.button("✅", key=f"done_{i}_{habit['name']}"):
                    if today not in habit.get('history', []):
                        habit['streak'] = habit.get('streak', 0) + 1
                        habit['history'] = habit.get('history', [])
                        habit['history'].append(today)
                        st.success(f"Отличная работа! Стрик: {habit['streak']} дней")
                        st.rerun()
            
            with col3:
                if st.button("❌", key=f"miss_{i}_{habit['name']}"):
                    habit['streak'] = 0
                    habit['history'] = [d for d in habit.get('history', []) if d != today]
                    st.warning("Стрик сброшен. Начните заново!")
                    st.rerun()
            
            with col4:
                if st.button("🗑️", key=f"delete_{i}_{habit['name']}"):
                    # Безопасное удаление по имени привычки
                    st.session_state.habits = [h for h in st.session_state.habits if h['name'] != habit['name']]
                    st.success(f"Привычка '{habit['name']}' удалена!")
                    st.rerun()
            
            st.divider()
    
    def _energy_tracker(self):
        """Трекер энергии - ИСПРАВЛЕННЫЙ"""
        st.subheader("⚡ Трекер энергии")
        
        today = date.today().isoformat()
        
        # Проверяем, не заполнена ли уже энергия на сегодня
        today_energy = None
        for entry in st.session_state.energy_data:
            if entry.get('date') == today:
                today_energy = entry
                break
        
        if today_energy:
            st.success("✅ Энергия на сегодня уже заполнена!")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Физическая", f"{today_energy.get('physical', 0)}/10")
            with col2:
                st.metric("Ментальная", f"{today_energy.get('mental', 0)}/10")
            with col3:
                st.metric("Эмоциональная", f"{today_energy.get('emotional', 0)}/10")
            with col4:
                st.metric("Общая", f"{today_energy.get('overall', 0):.1f}/10")
            
            if today_energy.get('factors'):
                st.write(f"**Факторы влияния:** {today_energy['factors']}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Редактировать запись", key="edit_energy_btn", use_container_width=True):
                    # Удаляем сегодняшнюю запись для редактирования
                    st.session_state.energy_data = [e for e in st.session_state.energy_data if e.get('date') != today]
                    st.rerun()
            with col2:
                if st.button("📊 Посмотреть историю", key="view_energy_history", use_container_width=True):
                    self._show_energy_history()
            
            return
        
        st.info("Заполните уровень энергии на сегодня")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**💪 Физическая энергия**")
            st.caption("Сила, бодрость, здоровье")
            physical = st.slider("Уровень", 1, 10, 5, key="physical_energy_slider", label_visibility="collapsed")
        
        with col2:
            st.write("**🧠 Ментальная энергия**")
            st.caption("Фокус, концентрация, ясность")
            mental = st.slider("Уровень", 1, 10, 5, key="mental_energy_slider", label_visibility="collapsed")
        
        with col3:
            st.write("**😊 Эмоциональная энергия**")
            st.caption("Настроение, мотивация, удовлетворение")
            emotional = st.slider("Уровень", 1, 10, 5, key="emotional_energy_slider", label_visibility="collapsed")
        
        # Автоматический расчет общей энергии
        overall = (physical + mental + emotional) / 3
        
        st.metric("🌀 Общий уровень энергии", f"{overall:.1f}/10")
        
        # Визуализация энергии
        energy_data = {
            'Тип энергии': ['Физическая', 'Ментальная', 'Эмоциональная'],
            'Уровень': [physical, mental, emotional]
        }
        
        fig = px.bar(
            energy_data, 
            x='Тип энергии', 
            y='Уровень',
            title="Распределение энергии",
            range_y=[0, 10],
            color='Уровень',
            color_continuous_scale=['red', 'yellow', 'green']
        )
        st.plotly_chart(fig, use_container_width=True)
        
        factors = st.text_area(
            "📝 Что влияло на энергию сегодня?", 
            placeholder="Хороший сон, стресс на работе, продуктивная тренировка, конфликт...",
            key="energy_factors_input"
        )
        
        if st.button("💾 Сохранить данные энергии", key="save_energy_btn", use_container_width=True):
            energy_entry = {
                'date': today,
                'physical': physical,
                'mental': mental, 
                'emotional': emotional,
                'overall': round(overall, 1),
                'factors': factors
            }
            st.session_state.energy_data.append(energy_entry)
            st.success("✅ Данные энергии сохранены!")
            st.rerun()
    
    def _show_energy_history(self):
        """Показать историю энергии"""
        st.subheader("📈 История энергии")
        
        if not st.session_state.energy_data:
            st.info("Нет данных об энергии")
            return
        
        # Сортируем данные по дате
        sorted_data = sorted(st.session_state.energy_data, key=lambda x: x.get('date', ''))
        
        # Создаем DataFrame для отображения
        energy_df = pd.DataFrame(sorted_data[-10:])  # Последние 10 записей
        
        if not energy_df.empty:
            # Отображаем таблицу
            st.dataframe(
                energy_df[['date', 'physical', 'mental', 'emotional', 'overall']],
                use_container_width=True,
                column_config={
                    "date": "Дата",
                    "physical": "Физ.",
                    "mental": "Мент.", 
                    "emotional": "Эмоц.",
                    "overall": "Общая"
                }
            )
            
            # График тренда
            if len(energy_df) > 1:
                fig = px.line(
                    energy_df, 
                    x='date', 
                    y='overall',
                    title="Тренд общей энергии",
                    markers=True
                )
                fig.update_layout(yaxis_range=[0, 10])
                st.plotly_chart(fig, use_container_width=True)
    
    def _focus_tracker(self):
        """Трекер фокуса - ИСПРАВЛЕННЫЙ"""
        st.subheader("🎯 Трекер глубокой работы")
        
        with st.form("focus_session_form", clear_on_submit=True):
            st.write("**Добавить сессию фокуса**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                task = st.text_input(
                    "Задача", 
                    placeholder="Над чем работаете?",
                    key="focus_task_input"
                )
                start_time = st.time_input(
                    "Время начала", 
                    datetime.time(9, 0), 
                    key="focus_start_time"
                )
            
            with col2:
                end_time = st.time_input(
                    "Время окончания", 
                    datetime.time(11, 0), 
                    key="focus_end_time"
                )
                distractions = st.number_input(
                    "Количество отвлечений", 
                    0, 50, 0,
                    key="focus_distractions"
                )
            
            # Расчет длительности
            duration_minutes = (datetime.datetime.combine(date.today(), end_time) - 
                              datetime.datetime.combine(date.today(), start_time)).seconds // 60
            
            st.write(f"**⏱️ Длительность:** {duration_minutes // 60} ч {duration_minutes % 60} мин")
            
            quality = st.slider(
                "Качество работы", 
                1, 10, 7,
                key="focus_quality",
                help="1 - очень низкое, 10 - отличное"
            )
            
            notes = st.text_area(
                "Заметки о сессии", 
                placeholder="Что получилось хорошо? Что можно улучшить? Какие были инсайты?",
                key="focus_notes"
            )
            
            submitted = st.form_submit_button(
                "💾 Зафиксировать сессию", 
                use_container_width=True,
                key="submit_focus_session"
            )
            
            if submitted:
                if not task:
                    st.error("❌ Введите задачу для сессии")
                elif duration_minutes <= 0:
                    st.error("❌ Время окончания должно быть позже времени начала")
                else:
                    focus_session = {
                        'date': date.today().isoformat(),
                        'task': task,
                        'start_time': start_time.isoformat(),
                        'end_time': end_time.isoformat(),
                        'duration': duration_minutes,
                        'distractions': distractions,
                        'quality': quality,
                        'notes': notes
                    }
                    st.session_state.focus_sessions.append(focus_session)
                    st.success("✅ Сессия глубокой работы сохранена!")
                    st.rerun()
        
        # История сессий
        if st.session_state.focus_sessions:
            st.divider()
            st.subheader("📊 История сессий")
            
            # Последние 5 сессий
            recent_sessions = st.session_state.focus_sessions[-5:]
            
            for i, session in enumerate(reversed(recent_sessions)):
                with st.expander(f"📅 {session.get('date', 'Неизвестно')} - {session.get('task', 'Без названия')}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f"**Длительность:** {session.get('duration', 0) // 60}ч {session.get('duration', 0) % 60}м")
                        st.write(f"**Отвлечения:** {session.get('distractions', 0)}")
                    
                    with col2:
                        st.write(f"**Качество:** {session.get('quality', 0)}/10")
                    
                    with col3:
                        if session.get('notes'):
                            st.write(f"**Заметки:** {session['notes']}")
    
    def _progress_tracker(self):
        """Трекер прогресса - ИСПРАВЛЕННЫЙ"""
        st.subheader("📊 Трекер прогресса 1% в день")
        
        st.info("""
        **Принцип 1% в день:** 
        Небольшие ежедневные улучшения приводят к значительным результатам со временем.
        Через год вы станете в 37 раз лучше!
        """)
        
        today = date.today().isoformat()
        
        # Проверяем, не заполнен ли уже прогресс на сегодня
        today_progress = None
        for entry in st.session_state.progress_data:
            if entry.get('date') == today:
                today_progress = entry
                break
        
        if today_progress:
            st.success("✅ Прогресс на сегодня уже заполнен!")
            
            if today_progress.get('wins'):
                st.write("**🎉 Сегодняшние победы:**")
                st.write(today_progress['wins'])
            
            if today_progress.get('improvements'):
                st.write("**📈 Улучшения:**")
                st.write(today_progress['improvements'])
            
            if today_progress.get('learned'):
                st.write("**🎓 Новые знания:**")
                st.write(today_progress['learned'])
            
            if st.button("✏️ Редактировать прогресс", key="edit_progress_btn"):
                st.session_state.progress_data = [p for p in st.session_state.progress_data if p.get('date') != today]
                st.rerun()
            
            return
        
        # Форма для заполнения прогресса
        with st.form("progress_form"):
            st.write("**Заполните прогресс на сегодня**")
            
            wins = st.text_area(
                "🎉 Маленькие победы сегодня:",
                placeholder="Что хорошего сегодня сделали? (прочитал 20 страниц, сделал зарядку, выучил новое слово...)",
                key="progress_wins"
            )
            
            improvements = st.text_area(
                "📈 Как стали на 1% лучше:",
                placeholder="Какие навыки улучшили? Что нового поняли? (улучшил навык..., понял..., научился...)",
                key="progress_improvements"
            )
            
            learned = st.text_area(
                "🎓 Новые знания и инсайты:",
                placeholder="Что нового узнали? Какие инсайты были?",
                key="progress_learned"
            )
            
            submitted = st.form_submit_button("💾 Сохранить прогресс", use_container_width=True)
            
            if submitted:
                progress_entry = {
                    'date': today,
                    'wins': wins,
                    'improvements': improvements,
                    'learned': learned
                }
                st.session_state.progress_data.append(progress_entry)
                st.success("✅ Прогресс сохранен! Вы на шаг ближе к лучшей версии себя!")
                st.rerun()
        
        # История прогресса
        if st.session_state.progress_data:
            st.divider()
            st.subheader("📅 История прогресса")
            
            # Последние 7 записей
            recent_progress = st.session_state.progress_data[-7:]
            
            for entry in reversed(recent_progress):
                with st.expander(f"📅 {entry.get('date', 'Неизвестно')}"):
                    if entry.get('wins'):
                        st.write("**Победы:**", entry['wins'])
                    if entry.get('improvements'):
                        st.write("**Улучшения:**", entry['improvements'])
                    if entry.get('learned'):
                        st.write("**Знания:**", entry['learned'])

    # Остальные методы остаются без изменений
    def dashboard_section(self):
        """Главная панель управления"""
        st.markdown('<div class="main-header">🚀 RISE System</div>', unsafe_allow_html=True)
        st.write("Добро пожаловать в систему RISE!")
        
        # Быстрые действия
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("💪 Отметить привычки", use_container_width=True):
                st.session_state.current_section = "📈 Трекеры"
                st.rerun()
        with col2:
            if st.button("⚡ Заполнить энергию", use_container_width=True):
                st.session_state.current_section = "📈 Трекеры"
                st.rerun()
        with col3:
            if st.button("📝 Дневник", use_container_width=True):
                st.session_state.current_section = "📝 Дневники"
                st.rerun()

    def diagnostics_section(self):
        st.header("🔍 Диагностика")
        st.write("Раздел диагностики")

    def challenges_section(self):
        st.header("⚡ Челенджи")
        st.write("Раздел челленджей")

    def planning_section(self):
        st.header("🎯 Планирование")
        st.write("Раздел планирования")

    def journals_section(self):
        st.header("📝 Дневники")
        st.write("Раздел дневников")

    def emergency_section(self):
        st.header("🆘 Помощь")
        st.write("Раздел помощи")

    def settings_section(self):
        st.header("⚙️ Настройки")
        st.write("Раздел настроек")

    def run(self):
        """Запуск приложения"""
        with st.sidebar:
            st.markdown('<div class="main-header">🚀 RISE</div>', unsafe_allow_html=True)
            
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
            
            selected_section = st.radio("Навигация", list(sections.keys()), 
                                      index=list(sections.keys()).index(st.session_state.current_section))
            
            if selected_section != st.session_state.current_section:
                st.session_state.current_section = selected_section
                st.rerun()
        
        sections[st.session_state.current_section]()

# Запуск приложения
if __name__ == "__main__":
    app = RISEApp()
    app.run()
