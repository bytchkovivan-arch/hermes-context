import React, { useEffect, useState } from "react";\nimport * as Notifications from "expo-notifications";\nimport AsyncStorage from "@react-native-async-storage/async-storage";\nimport * as SecureStore from "expo-secure-store";
import * as ImagePicker from "expo-image-picker";
import { SafeAreaView, ScrollView, View, Text, TextInput, Pressable, Alert, StyleSheet } from "react-native";

// Set this to the reachable API host when running on a phone/simulator.
const authHeaders = async (extra:any={}) => {
  const token = await SecureStore.getItemAsync("virellia.token");
  return { ...extra, ...(token ? { Authorization: `Bearer ${token}` } : {}) };
};
const API_URL = process.env.EXPO_PUBLIC_API_URL || "http://localhost:8000";

// Durable offline outbox and response cache (prototype; backend idempotency is still required).
type PendingWrite = { id: string; path: string; method: string; body: any; createdAt: string };
const OUTBOX_KEY = "virellia.sync.outbox.v1";
const CACHE_PREFIX = "virellia.sync.cache.v1:";
const readOutbox = async (): Promise<PendingWrite[]> => {
  try { return JSON.parse((await AsyncStorage.getItem(OUTBOX_KEY)) || "[]"); } catch { return []; }
};
const enqueueWrite = async (path: string, method: string, body: any) => {
  const queue = await readOutbox();
  queue.push({ id: `${Date.now()}-${Math.random().toString(36).slice(2)}`, path, method, body, createdAt: new Date().toISOString() });
  await AsyncStorage.setItem(OUTBOX_KEY, JSON.stringify(queue));
};
const cacheValue = async (key: string, value: any) => AsyncStorage.setItem(CACHE_PREFIX + key, JSON.stringify(value));
const readCached = async (key: string) => {
  try { const raw = await AsyncStorage.getItem(CACHE_PREFIX + key); return raw ? JSON.parse(raw) : null; } catch { return null; }
};


type Goal = { id: number; goal_type: string; target_value: number; unit: string; target_date?: string | null; notes?: string | null };

const Button = ({ label, onPress }: { label: string; onPress: () => void }) => (
  <Pressable style={styles.button} onPress={onPress}><Text style={styles.buttonText}>{label}</Text></Pressable>
);
const Field = ({ label, value, onChangeText, placeholder }: any) => (
  <View style={styles.field}><Text style={styles.label}>{label}</Text><TextInput style={styles.input} value={value} onChangeText={onChangeText} placeholder={placeholder} /></View>
);

export default function App() {
  const [tab, setTab] = useState("today");
  const [language, setLanguage] = useState<"ru"|"en"|"zh">("ru");
  const [authMode, setAuthMode] = useState<"login"|"register">("register");
  const [accountId, setAccountId] = useState<string>("demo-user");
  const [authToken, setAuthToken] = useState<string>("");\n  const [syncStatus, setSyncStatus] = useState<"idle"|"syncing"|"ok"|"error">("idle");
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authName, setAuthName] = useState("");
  const [showAuth, setShowAuth] = useState(false);
  const tr = (ru:string,en:string,zh:string) => language==="ru" ? ru : language==="en" ? en : zh;
  useEffect(() => { (async()=> {
    const savedLang = await AsyncStorage.getItem("virellia.language");
    if (savedLang === "ru" || savedLang === "en" || savedLang === "zh") setLanguage(savedLang);
    const token = await SecureStore.getItemAsync("virellia.token");
    const id = await AsyncStorage.getItem("virellia.accountId");
    if (token && id) { setAuthToken(token); setAccountId(id); }
  })(); }, []);
  useEffect(() => { if (authToken) checkSessionAndSync(); }, [authToken]);
  const chooseLanguage = async (value:"ru"|"en"|"zh") => {
    setLanguage(value); await AsyncStorage.setItem("virellia.language", value);
  };
  const checkSessionAndSync = async () => {
    if (!authToken) { setSyncStatus("error"); return; }
    setSyncStatus("syncing");
    try {
      const res = await fetch(`${API_URL}/api/auth/session`, {headers: await authHeaders()});
      if (!res.ok) throw new Error("Session expired");
      const data = await res.json();
      setAccountId(String(data.account.id));
      setSyncStatus("ok");
      await AsyncStorage.setItem("virellia.accountId",String(data.account.id));
    } catch { setSyncStatus("error"); }
  };
  const submitAuth = async () => {
    try {
      const endpoint = authMode === "register" ? "/api/auth/register" : "/api/auth/login";
      const payload:any = { email:authEmail.trim(), password:authPassword };
      if (authMode === "register") { payload.display_name=authName; payload.language=language; }
      const res = await fetch(`${API_URL}${endpoint}`, {method:"POST",headers:await authHeaders({"Content-Type":"application/json"}),body:JSON.stringify(payload)});
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Auth failed");
      await SecureStore.setItemAsync("virellia.token",data.access_token);
      await AsyncStorage.setItem("virellia.accountId",String(data.account.id));
      setAuthToken(data.access_token); setAccountId(String(data.account.id)); setShowAuth(false);
      Alert.alert(tr("Готово","Welcome","欢迎"),tr("Аккаунт создан/вход выполнен","Account created / signed in","账户已创建 / 已登录"));
    } catch(e:any) { Alert.alert(tr("Ошибка входа","Sign-in error","登录错误"),e.message || tr("Проверь backend","Check the backend","请检查后端")); }
  };
  const logout = async () => { await SecureStore.deleteItemAsync("virellia.token"); await AsyncStorage.removeItem("virellia.accountId"); setAuthToken(""); setAccountId("demo-user"); setShowAuth(true); };
\n  const [coreHabits, setCoreHabits] = useState<any[]>([]);\n  const [coreTrends, setCoreTrends] = useState<any[]>([]);
  const [historyPeriod, setHistoryPeriod] = useState("90d");
  const [historyData, setHistoryData] = useState<any>(null);
  const [historyBusy, setHistoryBusy] = useState(false);\n  const [healthIntel, setHealthIntel] = useState<any>(null);\n  const [baselineData, setBaselineData] = useState<any>(null);\n  const [insightsData, setInsightsData] = useState<any>(null);\n  const [insightsBusy, setInsightsBusy] = useState(false);\n  const [weeklyReport, setWeeklyReport] = useState<any>(null);\n  const [weeklyBusy, setWeeklyBusy] = useState(false);\n  const [coachBusy, setCoachBusy] = useState(false);\n  const [coachQuestion, setCoachQuestion] = useState("Как улучшить восстановление и энергию на следующей неделе?");\n  const [coachAnswer, setCoachAnswer] = useState<any>(null);
  const [coachPlan, setCoachPlan] = useState<any>(null);
  const [coachPlanBusy, setCoachPlanBusy] = useState(false);\n  const [coachReview, setCoachReview] = useState<any>(null);\n  const [coachReviewBusy, setCoachReviewBusy] = useState(false);\n  const [intelBusy, setIntelBusy] = useState(false);\n  const [corePlan, setCorePlan] = useState<any[]>([]);
  const [reminders, setReminders] = useState<any[]>([]);
  const [foodDiary, setFoodDiary] = useState<any[]>([]);
  const [foodName, setFoodName] = useState("");
  const [foodMeal, setFoodMeal] = useState("snack");
  const [foodPortion, setFoodPortion] = useState("100");
  const [foodKcal, setFoodKcal] = useState("0");
  const [foodProtein, setFoodProtein] = useState("0");
  const [foodFat, setFoodFat] = useState("0");
  const [foodCarbs, setFoodCarbs] = useState("0");
  const [foodSummary, setFoodSummary] = useState<any>({ calories: 0, protein_g: 0, fat_g: 0, carbs_g: 0 });
  const [photoCandidate, setPhotoCandidate] = useState<any>(null);
  const [photoBusy, setPhotoBusy] = useState(false);

  const [reminderTitle, setReminderTitle] = useState("Время для привычки");
  const [reminderMessage, setReminderMessage] = useState("Сделай короткий check-in и отметь привычку");
  const [reminderTime, setReminderTime] = useState("20:00");
  const [reminderType, setReminderType] = useState("habit");
  const [reminderDays, setReminderDays] = useState("0,1,2,3,4,5,6");
  const [snoozeMinutes, setSnoozeMinutes] = useState("10");
  const [profile, setProfile] = useState<any>({ display_name: "", birth_year: "", height_cm: "", preferred_units: "metric", goals: ["energy", "strength"], activity_level: "", sleep_schedule: "", preferences: {} });
  const [checkin, setCheckin] = useState<any>({ energy: "5", mood: "5", stress: "5", subjective_sleep: "5", recovery: "5", notes: "" });
  const [todayData, setTodayData] = useState<any>({ profile_complete: false, checkin: null, metrics: [], score: null, message: "Нет сохранённых измерений" });
  const [garminStatus, setGarminStatus] = useState<any>({ connected: false, mode: "manual_or_file_import_ready", imported_metric_records: 0, message: "Проверка статуса…" });\n  const [weeklyTrends, setWeeklyTrends] = useState<any>(null);\n  const [progressScore, setProgressScore] = useState<any>(null);\n  const [progressBusy, setProgressBusy] = useState(false);
  const [adaptiveBaseline, setAdaptiveBaseline] = useState<any>(null);
  const [baselineBusy, setBaselineBusy] = useState(false);

  const [eventTitle, setEventTitle] = useState("");
  const [eventBody, setEventBody] = useState("");
  const [events, setEvents] = useState<any[]>([]);
  const [editEventId, setEditEventId] = useState<number|null>(null);
  const [editEventTitle, setEditEventTitle] = useState("");
  const [editEventBody, setEditEventBody] = useState("");
  const [editEventMood, setEditEventMood] = useState("neutral");
  const [editFoodId, setEditFoodId] = useState<number|null>(null);
  const [editFoodName, setEditFoodName] = useState("");
  const [editFoodKcal, setEditFoodKcal] = useState("0");
  const [editFoodProtein, setEditFoodProtein] = useState("0");
  const [editFoodFat, setEditFoodFat] = useState("0");
  const [editFoodCarbs, setEditFoodCarbs] = useState("0");

  const [goals, setGoals] = useState<Goal[]>([]);
  const [goalType, setGoalType] = useState("weight");
  const [goalValue, setGoalValue] = useState("69");
  const [goalUnit, setGoalUnit] = useState("kg");
  const [goalDate, setGoalDate] = useState("");
  const [goalNotes, setGoalNotes] = useState("");

  const [cuisines, setCuisines] = useState("Русская, средиземноморская");
  const [meals, setMeals] = useState("3");
  const [calories, setCalories] = useState("2200");
  const [protein, setProtein] = useState("120");
  const [fat, setFat] = useState("70");
  const [carbs, setCarbs] = useState("250");
  const [budget, setBudget] = useState("");
  const [nutritionNotes, setNutritionNotes] = useState("");

  const [excluded, setExcluded] = useState("");
  const [allergies, setAllergies] = useState("");
  const [intolerances, setIntolerances] = useState("");
  const [pattern, setPattern] = useState("");
  const [doctorText, setDoctorText] = useState("");

  const request = async (path: string, method = "GET", body?: any) => {
    const url = `${API_URL}${path}${path.includes("?") ? "&" : "?"}user_id=${accountId}`;
    try {
      const res = await fetch(url, { method, headers: await authHeaders({ "Content-Type": "application/json" }), body: body ? JSON.stringify(body) : undefined });
      if (!res.ok) throw new Error(`API error ${res.status}`);
      const data = await res.json();
      if (method === "GET") await cacheValue(path, data);
      return data;
    } catch (error) {
      if (method !== "GET") {
        await enqueueWrite(path, method, body);
        setSyncStatus("error");
        return { queued_offline: true };
      }
      const cached = await readCached(path);
      if (cached !== null) return cached;
      throw error;
    }
  };

  const syncPendingWrites = async () => {
    if (!authToken) return;
    const queue = await readOutbox();
    if (!queue.length) return;
    setSyncStatus("syncing");
    const remaining: PendingWrite[] = [];
    for (const item of queue) {
      try {
        const res = await fetch(`${API_URL}${item.path}${item.path.includes("?") ? "&" : "?"}user_id=${accountId}`, {
          method: item.method,
          headers: await authHeaders({ "Content-Type": "application/json", "Idempotency-Key": item.id }),
          body: item.body ? JSON.stringify(item.body) : undefined
        });
        if (!res.ok) { remaining.push(item); continue; }
        await res.json().catch(() => null);
      } catch { remaining.push(item); }
    }
    await AsyncStorage.setItem(OUTBOX_KEY, JSON.stringify(remaining));
    setSyncStatus(remaining.length ? "error" : "ok");
  };

  const load = async () => {
    try {
      const journalRes = await fetch(`${API_URL}/journal`, { headers: await authHeaders() });\n      const journal = journalRes.ok ? await journalRes.json() : [];
      setEvents(journal);
      const [g, p, r, rem, fd, fs, dashboard, garmin, trends] = await Promise.all([
        request("/api/goals"), request("/api/nutrition/profile"), request("/api/nutrition/restrictions"), request("/api/longevity/reminders"), request("/api/nutrition/diary"), request("/api/nutrition/diary/daily-summary"), request("/api/longevity/today"), request("/api/integrations/garmin/status"), request("/api/longevity/weekly-trends")
      ]);
      setTodayData(dashboard); setGarminStatus(garmin); setWeeklyTrends(trends);
      setGoals(g); setReminders(rem); setFoodDiary(fd); setFoodSummary(fs);
      setCuisines((p.preferred_cuisines || []).join(", "));
      setMeals(String(p.meals_per_day ?? 3));
      setCalories(p.daily_calorie_target == null ? "" : String(p.daily_calorie_target));
      setProtein(p.protein_g == null ? "" : String(p.protein_g));
      setFat(p.fat_g == null ? "" : String(p.fat_g));
      setCarbs(p.carbs_g == null ? "" : String(p.carbs_g));
      setBudget(p.budget_per_day == null ? "" : String(p.budget_per_day));
      setNutritionNotes(p.notes || "");
      setExcluded((r.excluded_foods || []).join(", "));
      setAllergies((r.allergies || []).join(", "));
      setIntolerances((r.intolerances || []).join(", "));
      setPattern(r.dietary_pattern || "");
      setDoctorText(r.doctor_guidance_text || "");
    } catch { /* backend may be offline during initial UI preview */ }
  };
  useEffect(() => { load(); }, []);

  const createReminder = async () => {
    if (!reminderTitle.trim() || !/^([01]\\d|2[0-3]):[0-5]\\d$/.test(reminderTime)) {
      Alert.alert("Проверь напоминание", "Укажи название и время в формате ЧЧ:ММ."); return;
    }
    try {
      await request("/api/longevity/reminders", "POST", { title: reminderTitle.trim(), message: reminderMessage.trim() || null, reminder_type: reminderType, reminder_time: reminderTime, weekdays: reminderDays.trim() ? reminderDays.split(",").map(x => Number(x.trim())).filter(x => x >= 0 && x <= 6) : [], snooze_minutes: Number(snoozeMinutes) || 10, enabled: true });
      const permission = await Notifications.requestPermissionsAsync();
      if (permission.granted) {
        const [hour, minute] = reminderTime.split(":").map(Number);
        const days = reminderDays.trim() ? reminderDays.split(",").map(x => Number(x.trim())).filter(x => x >= 0 && x <= 6) : [0,1,2,3,4,5,6];
        for (const day of days) {
          // Expo calendar weekday numbering: Sunday=1, Monday=2 ... Saturday=7
          const expoWeekday = day === 6 ? 1 : day + 2;
          await Notifications.scheduleNotificationAsync({
            content: { title: reminderTitle, body: reminderMessage || "Напоминание Virellia", data: { reminderType, snoozeMinutes: Number(snoozeMinutes) || 10 } },
            trigger: { type: Notifications.SchedulableTriggerInputTypes.WEEKLY, weekday: expoWeekday, hour, minute }
          });
        }
        Alert.alert("Напоминание создано", "Сохранено в Virellia и запланировано на этом устройстве ежедневно.");
      } else {
        Alert.alert("Сохранено в приложении", "Разреши уведомления в настройках устройства, чтобы получать напоминания.");
      }
      await load();
    } catch { Alert.alert("Ошибка", "Не удалось создать напоминание. Проверь API и Expo Notifications."); }
  };

  const saveEventEdit = async () => {
    if (!editEventId) return;
    try {
      const current = events.find((e:any)=>e.id===editEventId);
      await request(`/journal/${editEventId}`, "PUT", { title: editEventTitle, body: editEventBody, mood: editEventMood, expected_version: current?.version || 1 });
      setEditEventId(null); await load(); Alert.alert("Сохранено","Запись дневника обновлена.");
    } catch (e:any) { Alert.alert("Не удалось сохранить", e?.message || "Возможен конфликт изменений. Обнови данные и попробуй снова."); }
  };
  const deleteEvent = (e:any) => Alert.alert("Удалить запись?", e.title, [
    {text:"Отмена"},
    {text:"Удалить",style:"destructive",onPress:async()=>{try{await request(`/journal/${e.id}?expected_version=${e.version||1}`,"DELETE");await load();}catch{Alert.alert("Ошибка","Запись не удалена. Возможно, она была изменена на другом устройстве.");}}}
  ]);
  const pickFoodPhoto = async () => {
    try {
      const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ["images"], allowsEditing: true, quality: 0.6, base64: true });
      if (result.canceled || !result.assets?.[0]?.base64) return;
      setPhotoBusy(true);
      const candidate = await request("/api/nutrition/photo-analysis", "POST", { image_data_base64: result.assets[0].base64, locale: language, meal_context: foodMeal });
      setPhotoCandidate(candidate);
      setFoodName((candidate.foods || []).map((f:any)=>f.name).join(", "));
      setFoodPortion(String(Math.round(candidate.total_portion_g || 100)));
      setFoodKcal(String(Math.round(candidate.total_calories || 0)));
      setFoodProtein(String(Math.round(candidate.protein_g || 0)));
      setFoodFat(String(Math.round(candidate.fat_g || 0)));
      setFoodCarbs(String(Math.round(candidate.carbs_g || 0)));
      Alert.alert("AI-оценка готова", "Проверь название блюда, порцию и КЖБУ. Это приблизительная оценка по фото.");
    } catch (e:any) { Alert.alert("Не удалось проанализировать фото", e?.message || "Проверь подключение и настройки AI Gateway на сервере."); }
    finally { setPhotoBusy(false); }
  };
  const savePhotoReviewed = async () => {
    if (!photoCandidate || !foodName.trim()) return;
    try {
      await request("/api/nutrition/photo-analysis/save", "POST", { entry_date:new Date().toISOString().slice(0,10), meal_type:foodMeal, food_name:foodName.trim(), portion_g:Number(foodPortion)||100, calories:Number(foodKcal)||0, protein_g:Number(foodProtein)||0, fat_g:Number(foodFat)||0, carbs_g:Number(foodCarbs)||0, notes:`AI estimate; confidence ${(Number(photoCandidate.confidence||0)*100).toFixed(0)}%; user reviewed. ${((photoCandidate.caveats||[]).join(" "))}` });
      setPhotoCandidate(null); await load(); Alert.alert("Сохранено", "Проверенная оценка добавлена в дневник питания.");
    } catch(e:any) { Alert.alert("Не удалось сохранить",e?.message||"Ошибка сохранения"); }
  };
  const saveFoodEdit = async () => {
    if (!editFoodId) return;
    try {
      const current = foodDiary.find((f:any)=>f.id===editFoodId);
      await request(`/api/nutrition/diary/${editFoodId}`, "PUT", { entry_date:current?.entry_date||new Date().toISOString().slice(0,10), meal_type:current?.meal_type||"snack", food_name:editFoodName, portion_g:current?.portion_g||100, calories:Number(editFoodKcal)||0, protein_g:Number(editFoodProtein)||0, fat_g:Number(editFoodFat)||0, carbs_g:Number(editFoodCarbs)||0, source:current?.source||"manual", notes:current?.notes||null });
      setEditFoodId(null); await load(); Alert.alert("Сохранено","Запись питания обновлена.");
    } catch (e:any) { Alert.alert("Не удалось сохранить",e?.message||"Возможен конфликт. Обнови данные."); }
  };
  const deleteFood = (f:any) => Alert.alert("Удалить запись питания?",f.name||f.food_name,[
    {text:"Отмена"},
    {text:"Удалить",style:"destructive",onPress:async()=>{try{await request(`/api/nutrition/diary/${f.id}`,"DELETE");await load();}catch{Alert.alert("Ошибка","Запись не удалена. Обнови данные и попробуй снова.");}}}
  ]);

  const addFoodDiary = async () => {
    if (!foodName.trim()) { Alert.alert("Укажи продукт", "Добавь название блюда или продукта."); return; }
    try {
      await request("/api/nutrition/diary", "POST", {
        entry_date: new Date().toISOString().slice(0,10), meal_type: foodMeal,
        food_name: foodName.trim(), portion_g: Number(foodPortion) || 100,
        calories: Number(foodKcal) || 0, protein_g: Number(foodProtein) || 0,
        fat_g: Number(foodFat) || 0, carbs_g: Number(foodCarbs) || 0, source: "manual"
      });
      setFoodName(""); await load(); Alert.alert("Добавлено", "Запись питания сохранена.");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить запись питания."); }
  };

  const snoozeReminder = async (reminder:any) => {
    try {
      const mins = Math.max(1, Number(reminder.snooze_minutes) || 10);
      const seconds = mins * 60;
      await Notifications.scheduleNotificationAsync({
        content: { title: reminder.title, body: reminder.message || "Отложенное напоминание Virellia" },
        trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds }
      });
      Alert.alert("Отложено", `Напоминание появится через ${mins} минут.`);
    } catch { Alert.alert("Не удалось отложить", "Проверь разрешение на уведомления."); }
  };

  const saveLongevityProfile = async () => {
    try {
      await request("/api/longevity/profile", "PUT", { ...profile, birth_year: profile.birth_year ? Number(profile.birth_year) : null, height_cm: profile.height_cm ? Number(profile.height_cm) : null });
      await load(); Alert.alert("Профиль сохранён", "Данные профиля обновлены.");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить профиль. Проверь backend."); }
  };
  const saveDailyCheckin = async () => {
    try {
      const today = new Date().toISOString().slice(0,10);
      await request("/api/longevity/checkins", "POST", { checkin_date: today, energy: Number(checkin.energy), mood: Number(checkin.mood), stress: Number(checkin.stress), subjective_sleep: Number(checkin.subjective_sleep), recovery: Number(checkin.recovery), notes: checkin.notes || null });
      await load(); Alert.alert("Check-in сохранён", "Самочувствие записано.");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить check-in."); }
  };

  const saveEvent = async () => {
    if (!eventTitle.trim()) { Alert.alert("Добавь название", "Напиши, что произошло сегодня."); return; }
    try {
      const res = await fetch(`${API_URL}/journal`, { method: "POST", headers: await authHeaders({ "Content-Type": "application/json" }), body: JSON.stringify({ title: eventTitle.trim(), body: eventBody.trim() || null, mood: null }) });
      if (!res.ok) throw new Error("save failed");
      setEventTitle(""); setEventBody(""); await load(); Alert.alert("Запись добавлена", "Событие сохранено в дневнике.");
    } catch { Alert.alert("Не удалось сохранить", "Проверь, что backend запущен и адрес API указан правильно."); }
  };

  const saveGoal = async () => {
    try {
      await request("/api/goals", "POST", {
        goal_type: goalType, target_value: Number(goalValue), unit: goalUnit,
        target_date: goalDate || null, notes: goalNotes || null
      });
      setGoalNotes(""); await load(); Alert.alert("Сохранено", "Цель добавлена");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить. Проверьте адрес API и запущенный backend."); }
  };
  const deleteGoal = async (id: number) => {
    try { await request(`/api/goals/${id}`, "DELETE"); await load(); }
    catch { Alert.alert("Ошибка", "Не удалось удалить цель"); }
  };
  const saveProfile = async () => {
    try {
      await request("/api/nutrition/profile", "PUT", {
        preferred_cuisines: cuisines.split(",").map(x => x.trim()).filter(Boolean),
        meals_per_day: Number(meals), daily_calorie_target: calories ? Number(calories) : null,
        protein_g: protein ? Number(protein) : null, fat_g: fat ? Number(fat) : null,
        carbs_g: carbs ? Number(carbs) : null, budget_per_day: budget ? Number(budget) : null,
        notes: nutritionNotes || null
      });
      Alert.alert("Сохранено", "Профиль питания обновлён");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить профиль"); }
  };
  const saveRestrictions = async () => {
    try {
      await request("/api/nutrition/restrictions", "PUT", {
        excluded_foods: excluded.split(",").map(x => x.trim()).filter(Boolean),
        allergies: allergies.split(",").map(x => x.trim()).filter(Boolean),
        intolerances: intolerances.split(",").map(x => x.trim()).filter(Boolean),
        dietary_pattern: pattern || null, doctor_guidance_text: doctorText || null,
        doctor_guidance_structured: []
      });
      Alert.alert("Сохранено", "Ограничения сохранены");
    } catch { Alert.alert("Ошибка", "Не удалось сохранить ограничения"); }
  };

  return <SafeAreaView style={styles.container}>
    <View style={styles.brandRow}>
      <View style={styles.brandMark}><Text style={styles.brandV}>V</Text><Text style={styles.brandLeaf}>◆</Text></View>
      <View><Text style={styles.title}>Virellia</Text><Text style={styles.subtitle}>{tr("Дневник здоровья, энергии и образа жизни","Health, energy & lifestyle journal","健康、精力与生活方式日记")}</Text></View>
    </View>
    <View style={styles.welcomeCard}><Text style={styles.welcomeTitle}>{tr("Твоя жизнь. Твои данные. Твой баланс.","Your life. Your data. Your balance.","你的生活，你的数据，你的平衡。")}</Text><Text style={styles.welcomeText}>{tr("Цели, питание и рекомендации — в одном пространстве.","Goals, nutrition and guidance in one place.","目标、营养与建议，一站式管理。")}</Text></View>
    {showAuth && <View style={styles.welcomeCard}>
      <Text style={styles.section}>{authMode==="register" ? tr("Создать аккаунт","Create account","创建账户") : tr("Войти","Sign in","登录")}</Text>
      {authMode==="register" && <Field label={tr("Имя","Name","姓名")} value={authName} onChangeText={setAuthName}/>}
      <Field label="Email" value={authEmail} onChangeText={setAuthEmail}/>
      <Field label={tr("Пароль (минимум 10 символов)","Password (10+ characters)","密码（至少10位）")} value={authPassword} onChangeText={setAuthPassword}/>
      <Button label={authMode==="register" ? tr("Зарегистрироваться","Create account","创建账户") : tr("Войти","Sign in","登录")} onPress={submitAuth}/>
      <Button label={authMode==="register" ? tr("Уже есть аккаунт? Войти","Already have an account? Sign in","已有账户？登录") : tr("Новый пользователь? Регистрация","New user? Register","新用户？注册")} onPress={()=>setAuthMode(authMode==="register"?"login":"register")}/>
      <Button label={tr("Закрыть","Close","关闭")} onPress={()=>setShowAuth(false)}/>
    </View>}
    <View style={styles.tabs}>
      {["today", "core", "history", "intelligence", "insights", "progress", "weekly", "coach", "profile", "goals", "nutrition", "food", "restrictions", "reminders", "settings"].map(t => <Pressable key={t} onPress={() => setTab(t)} style={[styles.tab, tab === t && styles.activeTab]}>
        <Text style={styles.tabText}>{t === "today" ? "Сегодня" : t === "core" ? "Longevity Core" : t === "intelligence" ? "Health Intelligence" : t === "progress" ? "Progress" : t === "profile" ? "Профиль" : t === "goals" ? "Цели" : t === "nutrition" ? "Профиль питания" : t === "food" ? "Дневник еды" : t === "reminders" ? tr("Уведомления","Reminders","提醒") : t === "settings" ? tr("Настройки","Settings","设置") : tr("Ограничения","Restrictions","限制")}</Text>
      </Pressable>)}
    </View>
    <ScrollView contentContainerStyle={styles.content}>
      {tab === "history" && <View style={styles.section}>
        <Text style={styles.heading}>{tr("История здоровья","Health history","健康历史")}</Text>
        <Text style={styles.muted}>{tr("90 дней — понедельно · 365 дней — помесячно · 10 лет — поквартально","90 days weekly · 365 days monthly · 10 years quarterly","90天按周 · 365天按月 · 10年按季度")}</Text>
        <View style={styles.row}>{[["90d",tr("90 дней","90 days","90天")],["365d",tr("365 дней","365 days","365天")],["10y",tr("10 лет","10 years","10年")]].map(([v,l]:any)=><Button key={v} label={l} onPress={async()=>{setHistoryPeriod(v);setHistoryBusy(true);try{const r=await fetch(`${API_URL}/api/longevity/health-history?period=${v}`,{headers:await authHeaders()});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Request failed");setHistoryData(d);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setHistoryBusy(false);}}}/>)}</View>
        {historyBusy && <Text>{tr("Загрузка…","Loading…","加载中…")}</Text>}
        {historyData?.points?.map((p:any)=><View key={p.period} style={styles.card}>
          <Text style={styles.heading}>{p.period} · {p.checkins} {tr("записей","check-ins","记录")}</Text>
          <Text>{tr("Энергия","Energy","精力")}: {p.energy_avg ?? "—"}　{tr("Сон","Sleep","睡眠")}: {p.sleep_avg ?? "—"}</Text>
          <Text>{tr("Восстановление","Recovery","恢复")}: {p.recovery_avg ?? "—"}　{tr("Настроение","Mood","心情")}: {p.mood_avg ?? "—"}</Text>
          <Text>{tr("Стресс","Stress","压力")}: {p.stress_avg ?? "—"}</Text>
        </View>)}
        <Text style={styles.muted}>{historyData?.note || tr("Выбери период, чтобы загрузить агрегаты","Choose a period to load aggregates","选择周期以加载汇总")}</Text>
      </View>}
      {tab === "coach" && <View style={styles.section}>
        <Text style={styles.heading}>Personal AI Longevity Coach</Text>
        <Text style={styles.muted}>Задай вопрос о своём дневнике, измерениях и недельной динамике. Ответ строится только по доступным данным профиля и сопровождается ограничениями.</Text>
        <TextInput style={styles.input} value={coachQuestion} onChangeText={setCoachQuestion} multiline placeholder="Вопрос о здоровье, привычках или восстановлении"/>
        <Button label={coachBusy ? "Анализ…" : "Спросить AI-компаньона"} onPress={async()=>{setCoachBusy(true);try{const res=await fetch(`${API_URL}/api/coach/ask`,{method:"POST",headers:await authHeaders({"Content-Type":"application/json"}),body:JSON.stringify({question:coachQuestion,locale:language})});const data=await res.json();if(!res.ok)throw new Error(data.detail?.message||data.detail||"Coach request failed");setCoachAnswer(data);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setCoachBusy(false);}}}/>
        {coachAnswer && <View style={styles.card}>
          <Text style={styles.heading}>Ответ</Text><Text>{coachAnswer.answer}</Text>
          <Text style={styles.note}>Использованные данные: {coachAnswer.data_coverage?.checkin_days ?? 0} дней дневника · {coachAnswer.data_coverage?.measurement_count ?? 0} измерений</Text>
          {coachAnswer.caveats?.map((x:any,i:number)=><Text key={i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.note}>Модель: {coachAnswer.model} · Провайдер: {coachAnswer.provider}</Text>
        </View>}
        <Button label={coachPlanBusy ? "Составляю план…" : "Составить персональный план на 7 дней"} onPress={async()=>{setCoachPlanBusy(true);try{const res=await fetch(`${API_URL}/api/coach/weekly-plan`,{method:"POST",headers:await authHeaders({"Content-Type":"application/json"}),body:JSON.stringify({locale:language,days:7})});const data=await res.json();if(!res.ok)throw new Error(data.detail?.message||data.detail||"Weekly plan failed");setCoachPlan(data);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setCoachPlanBusy(false);}}}/>
        <Button label={coachReviewBusy ? "Анализирую выполнение…" : "Разобрать выполнение плана и скорректировать следующую неделю"} onPress={async()=>{setCoachReviewBusy(true);try{const res=await fetch(`${API_URL}/api/coach/plan-review`,{method:"POST",headers:await authHeaders({"Content-Type":"application/json"}),body:JSON.stringify({locale:language,days:7})});const data=await res.json();if(!res.ok)throw new Error(data.detail?.message||data.detail||"Plan review failed");setCoachReview(data);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setCoachReviewBusy(false);}}}/>
        {coachReview && <View style={styles.card}>
          <Text style={styles.heading}>Разбор выполнения плана</Text>
          <Text>{coachReview.review?.summary}</Text>
          <Text style={styles.note}>Выполнено: {coachReview.plan_stats?.completed || 0} · Запланировано: {coachReview.plan_stats?.planned || 0} · Пропущено: {coachReview.plan_stats?.skipped || 0}</Text>
          <Text style={styles.heading}>Что получилось</Text>{coachReview.review?.wins?.map((x:any,i:number)=><Text key={"w"+i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.heading}>Наблюдения</Text>{coachReview.review?.barriers_or_patterns?.map((x:any,i:number)=><Text key={"b"+i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.heading}>Корректировка следующей недели</Text>{coachReview.review?.next_week_adjustments?.map((x:any,i:number)=><Text key={"n"+i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.heading}>Фокус</Text><Text>{coachReview.review?.suggested_focus}</Text>
          {coachReview.review?.caveats?.map((x:any,i:number)=><Text key={"c"+i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.note}>{coachReview.disclaimer} · {coachReview.model}</Text>
        </View>}
        {coachPlan && <View style={styles.card}>
          <Text style={styles.heading}>{coachPlan.title}</Text><Text>{coachPlan.summary}</Text>
          {coachPlan.actions?.map((a:any)=><View key={a.id} style={styles.item}>
            <Text style={styles.heading}>{a.date} · {a.title}</Text><Text>{a.description}</Text>
            <Text style={styles.note}>Статус: {a.status} · Приоритет: {a.priority}</Text>
            <Button label="Отметить выполненным" onPress={async()=>{try{const res=await fetch(`${API_URL}/api/longevity/action-plan/${a.id}/status`,{method:"PATCH",headers:await authHeaders({"Content-Type":"application/json"}),body:JSON.stringify({status:"completed"})});if(!res.ok)throw new Error("Не удалось обновить статус");setCoachPlan((prev:any)=>({...prev,actions:prev.actions.map((x:any)=>x.id===a.id?{...x,status:"completed"}:x)}));}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}}}/>
          </View>)}
          {coachPlan.caveats?.map((x:any,i:number)=><Text key={i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.note}>{coachPlan.disclaimer} · {coachPlan.model}</Text>
        </View>}
      </View>}
      {tab === "weekly" && <View style={styles.section}>
        <Text style={styles.heading}>AI Weekly Longevity Report</Text>
        <Text style={styles.muted}>Персональный недельный обзор записей и измерений. На этом этапе отчёт формируется статистически, без генеративного ИИ.</Text>
        <Button label={weeklyBusy ? "Формирование…" : "Сформировать отчёт"} onPress={async()=>{setWeeklyBusy(true);try{const res=await fetch(`${API_URL}/api/reports/weekly-longevity`,{headers:await authHeaders()});const data=await res.json();if(!res.ok)throw new Error(data.detail||"Weekly report failed");setWeeklyReport(data);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setWeeklyBusy(false);}}}/>
        {weeklyReport && <>
          <Text style={styles.note}>Период: {weeklyReport.period.from} — {weeklyReport.period.to} · Дней дневника: {weeklyReport.checkin_days}/7</Text>
          <Text style={styles.heading}>Изменения самочувствия</Text>
          {weeklyReport.checkin_comparison.map((x:any)=><View key={x.metric} style={styles.card}>
            <Text style={styles.heading}>{x.label}</Text>
            <Text>Текущая неделя: {x.current_week_average ?? "—"} · Прошлая: {x.previous_week_average ?? "—"}</Text>
            <Text>Изменение: {x.change ?? "нет сравнения"} · Записей: {x.current_samples}/{x.previous_samples}</Text>
          </View>)}
          <Text style={styles.heading}>Измерения</Text>
          {weeklyReport.measurement_comparison.map((x:any)=><View key={x.metric+x.unit} style={styles.card}>
            <Text style={styles.heading}>{x.metric} ({x.unit})</Text><Text>Текущая неделя: {x.current_week_average ?? "—"} · Прошлая: {x.previous_week_average ?? "—"}</Text>
            <Text>Количество: {x.current_samples}/{x.previous_samples}</Text>
          </View>)}
          <Text style={styles.heading}>Наблюдения</Text>
          {weeklyReport.highlights.map((x:any,i:number)=><Text key={i} style={styles.note}>• {x.text}</Text>)}
          <Text style={styles.heading}>Вопросы для следующей недели</Text>
          {weeklyReport.suggested_review_questions.map((x:any,i:number)=><Text key={i} style={styles.note}>• {x}</Text>)}
          <Text style={styles.note}>{weeklyReport.disclaimer}</Text>
        </>}
      </View>}
      {tab === "progress" && <View style={styles.section}>
        <Text style={styles.heading}>Longevity Progress Index</Text>
        <Text style={styles.muted}>Личный индекс динамики по доступным данным. Не медицинская оценка и не прогноз долголетия.</Text>
        <Button label={progressBusy ? "Считаю индекс…" : "Рассчитать индекс за 28 дней"} onPress={async()=>{setProgressBusy(true);try{const r=await fetch(`${API_URL}/api/longevity/progress-score?days=28`,{headers:await authHeaders()});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Progress score failed");setProgressScore(d);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setProgressBusy(false);}}}/>
        <Button label={baselineBusy ? "Сравниваю с личной базой…" : "Сравнить с личной базой (14 / 28 дней)"} onPress={async()=>{setBaselineBusy(true);try{const r=await fetch(`${API_URL}/api/longevity/adaptive-baseline?recent_days=14&baseline_days=28`,{headers:await authHeaders()});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Baseline comparison failed");setAdaptiveBaseline(d);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setBaselineBusy(false);}}}/>
        {adaptiveBaseline && <View style={styles.card}>
          <Text style={styles.heading}>Сравнение с личной базой</Text>
          <Text style={styles.note}>Сравнение последних {adaptiveBaseline.recent_days} дней с предыдущими {adaptiveBaseline.baseline_days}. Сравнимых показателей: {adaptiveBaseline.coverage?.metrics_comparable ?? 0} из {adaptiveBaseline.coverage?.metrics_with_data ?? 0}.</Text>
          {Object.entries(adaptiveBaseline.metrics||{}).map(([k,v]:any)=><View key={k} style={styles.item}>
            <Text style={styles.heading}>{v.label}</Text>
            <Text>Личная база: {v.baseline_mean ?? "—"} {v.unit||""} · Сейчас: {v.recent_mean ?? "—"} {v.unit||""}</Text>
            <Text>{v.trend==="improved"?"Положительная динамика":v.trend==="declined"?"Изменение в неблагоприятном направлении":v.trend==="stable"?"Без заметных изменений":v.trend==="changed"?"Изменение без оценки направления":"Недостаточно данных"}</Text>
            <Text style={styles.note}>Изменение: {v.absolute_change ?? "—"} {v.unit||""} ({v.percent_change===null?"—":`${v.percent_change}%`}) · записей: {v.baseline_samples}/{v.recent_samples}</Text>
          </View>)}
          <Text style={styles.note}>{adaptiveBaseline.method}</Text>
          <Text style={styles.note}>{adaptiveBaseline.disclaimer}</Text>
        </View>}
        {progressScore && <View style={styles.card}>
          <Text style={styles.heading}>{progressScore.score===null?"Недостаточно данных":`${progressScore.score} / 100`}</Text>
          <Text>{progressScore.label}</Text>
          <Text style={styles.note}>Доступно направлений: {progressScore.available_domains} из {progressScore.total_domains} · Check-in дней: {progressScore.checkin_days} · Измерений: {progressScore.measurement_count}</Text>
          {Object.entries(progressScore.domains||{}).map(([k,v]:any)=><View key={k} style={styles.item}><Text style={styles.heading}>{k==="wellbeing"?"Самочувствие":k==="movement"?"Движение":k==="sleep"?"Сон":k==="nutrition"?"Питание":"Привычки"}</Text><Text>{v===null?"Нет данных":`${v} / 100`}</Text><Text style={styles.note}>Метрики: {progressScore.coverage?.[k]?.available_metrics?.join(", ")||"нет"}</Text></View>)}
          <Text style={styles.note}>{progressScore.method}</Text>
          {progressScore.caveats?.map((x:any,i:number)=><Text key={i} style={styles.note}>• {x}</Text>)}
        </View>}
      </View>}
      {tab === "insights" && <View style={styles.section}>
        <Text style={styles.heading}>Health Insights Dashboard</Text>
        <Text style={styles.muted}>Графики и динамика дневника самочувствия и измерений за 30 дней. Данные сгруппированы по дням; несколько записей одного показателя усредняются.</Text>
        <Button label={insightsBusy ? "Загрузка…" : "Загрузить динамику"} onPress={async()=>{setInsightsBusy(true);try{const res=await fetch(`${API_URL}/api/insights/dashboard?days=30`,{headers:await authHeaders()});const data=await res.json();if(!res.ok)throw new Error(data.detail||"Dashboard request failed");setInsightsData(data);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setInsightsBusy(false);}}}/>
        <Text style={styles.note}>Дневник: {insightsData?.journal_days ?? "—"} дней · Измерения: {insightsData?.measurement_days ?? "—"} дней</Text>
        {insightsData?.journal_series?.map((series:any)=><View key={series.metric} style={styles.card}>
          <Text style={styles.heading}>{series.metric}</Text><Text>Среднее {series.average} · Последнее {series.latest} · диапазон {series.min}–{series.max} / 10</Text>
          <View style={{flexDirection:"row",alignItems:"flex-end",height:60,marginTop:8}}>
            {series.points.slice(-14).map((p:any,i:number)=><View key={p.date+i} style={{flex:1,height:Math.max(4,p.value*6),backgroundColor:"#4F8DAB",marginHorizontal:1,borderRadius:2}} />)}
          </View><Text style={styles.note}>Последние точки за период · шкала 0–10</Text>
        </View>)}
        {insightsData?.measurement_series?.map((series:any)=><View key={series.metric+series.unit} style={styles.card}>
          <Text style={styles.heading}>{series.metric} ({series.unit})</Text><Text>Среднее {series.average} · Последнее {series.latest} · диапазон {series.min}–{series.max}</Text>
          <Text style={styles.note}>Дней с данными: {series.samples}</Text>
        </View>)}
        <Text style={styles.note}>{insightsData?.disclaimer || "Пока нет загруженных данных. Добавь измерения и записи дневника."}</Text>
      </View>}
      {tab === "intelligence" && <View style={styles.section}>
        <Text style={styles.heading}>Personal Health Intelligence</Text>
        <Text style={styles.muted}>Личные ориентиры и сравнение недавних записей с предыдущим периодом. Это статистика дневника, не медицинская оценка.</Text>
        <Button label={intelBusy ? "Загрузка…" : "Обновить анализ"} onPress={async()=>{setIntelBusy(true);try{const headers=await authHeaders();const [b,h]=await Promise.all([fetch(`${API_URL}/api/longevity/personal-baselines?days=28`,{headers}),fetch(`${API_URL}/api/longevity/health-intelligence?days=28`,{headers})]);const bd=await b.json();const hd=await h.json();if(!b.ok)throw new Error(bd.detail||"Baseline request failed");if(!h.ok)throw new Error(hd.detail||"Trend request failed");setBaselineData(bd);setHealthIntel(hd);}catch(e:any){Alert.alert(tr("Ошибка","Error","错误"),e.message);}finally{setIntelBusy(false);}}}/>
        <Text style={styles.section}>Личная база · 28 дней</Text>
        {baselineData?.metrics?.map((m:any)=><View key={m.key} style={styles.card}>
          <Text style={styles.heading}>{m.label}</Text>
          <Text>Медиана: {m.median ?? "—"} {m.unit} · Среднее: {m.mean ?? "—"}</Text>
          <Text>Последнее: {m.latest ?? "—"} · Изменение к медиане: {m.difference_from_median ?? "—"}</Text>
          <Text style={styles.note}>Наблюдений: {m.samples}/14 для готовности личной базы · {m.baseline_ready ? "База сформирована" : "Пока мало данных"}</Text>
        </View>)}
        <Text style={styles.section}>Сравнение периодов</Text>
        {healthIntel?.comparisons?.map((m:any)=><View key={m.key} style={styles.card}>
          <Text style={styles.heading}>{m.label}</Text>
          <Text>Текущий период: {m.recent_average ?? "—"} ({m.recent_samples} записей)</Text>
          <Text>Предыдущий: {m.prior_average ?? "—"} ({m.prior_samples} записей)</Text>
          <Text>Разница: {m.change ?? "—"} · {m.interpretation}</Text>
        </View>)}
        <Text style={styles.note}>{baselineData?.disclaimer || healthIntel?.insight_note || "Нажми «Обновить анализ», чтобы рассчитать личные ориентиры."}</Text>
        <Text style={styles.note}>Изменения могут сопровождаться сном, нагрузкой, поездками, болезнью и полнотой записей. Анализ не определяет причинность, не диагностирует и не заменяет консультацию врача.</Text>
      </View>}
      {tab === "settings" && <>
        <Text style={styles.section}>{tr("Язык приложения","App language","应用语言")}</Text>
        <Button label="Русский 🇷🇺" onPress={()=>chooseLanguage("ru")}/>
        <Button label="English 🇬🇧" onPress={()=>chooseLanguage("en")}/>
        <Button label="简体中文 🇨🇳" onPress={()=>chooseLanguage("zh")}/>
        <Text style={styles.note}>{tr("Выбранный язык сохраняется на устройстве. Перевод пока покрывает основные элементы интерфейса; перевод всех полей и контента будет расширяться.","Your language is saved on this device. Translation currently covers core UI; field and content coverage will be expanded.","语言选择保存在设备上。目前翻译覆盖主要界面，后续将扩展全部字段和内容。")}</Text>
        <Text style={styles.section}>{tr("Синхронизация","Sync status","同步状态")}</Text>
        <Text style={styles.note}>{syncStatus==="ok" ? tr("Аккаунт подтверждён сервером. Данные API доступны для загрузки.","Account verified by server. API data is available to fetch.","账户已通过服务器验证，可从 API 获取数据。") : syncStatus==="syncing" ? tr("Проверка сессии…","Checking session…","正在验证会话…") : syncStatus==="error" ? tr("Нет действующей сессии или backend недоступен.","No valid session or backend unavailable.","会话无效或后端不可用。") : tr("Синхронизация не проверялась","Sync not checked","尚未检查同步")}</Text>
        <Button label={tr("Проверить подключение","Check connection","检查连接")} onPress={checkSessionAndSync}/>
        <Text style={styles.section}>Garmin · интеграция</Text>
        <View style={styles.item}><Text style={styles.itemText}>{garminStatus.connected ? "Подключён" : "Автоматическое подключение не настроено"}</Text><Text style={styles.note}>{garminStatus.message || "Статус интеграции"}</Text><Text style={styles.note}>Импортировано метрик: {garminStatus.imported_metric_records ?? 0}</Text></View>
        <Text style={styles.note}>Для прямой синхронизации нужен доступ к Garmin Health API и OAuth-конфигурация. Пока это статус и API-основа; данные Garmin автоматически не загружаются.</Text>
        <Text style={styles.section}>{tr("Аккаунт","Account","账户")}</Text>
        <Text style={styles.note}>{authToken ? tr("Вы вошли в аккаунт №","Signed in to account #","已登录账户 #")+accountId : tr("Пока используется локальный demo-профиль","Currently using a local demo profile","当前使用本地演示账户")}</Text>
        <Button label={authToken ? tr("Выйти","Sign out","退出登录") : tr("Регистрация / вход","Register / sign in","注册 / 登录")} onPress={()=>authToken ? logout() : setShowAuth(true)}/>
      </>}
      {tab === "today" && <>
        <View style={styles.dayHero}><Text style={styles.dayGreeting}>СРЕДА, 3 ДЕКАБРЯ</Text><Text style={styles.dayTitle}>Как проходит твой день?</Text><Text style={styles.dayHint}>Virellia собирает картину самочувствия, активности и привычек.</Text></View>
        <View style={styles.scoreCard}><Text style={styles.scoreLabel}>VIRELLIA LONGEVITY</Text><Text style={styles.scoreValue}>—</Text><Text style={styles.scoreCaption}>Индекс долголетия пока не рассчитывается. Приложение не подменяет реальные данные условной оценкой.</Text></View>
        <Text style={styles.section}>Сводка дня</Text>
        <View style={styles.scoreCard}><Text style={styles.scoreLabel}>САМОЧУВСТВИЕ</Text><Text style={styles.scoreValue}>{todayData.checkin ? `${todayData.checkin.energy || "—"}/10` : "—"}</Text><Text style={styles.scoreCaption}>Энергия по последнему check-in. Не медицинский показатель и не прогноз долголетия.</Text></View>
        <View style={styles.item}><Text style={styles.itemText}>Сон · {todayData.checkin?.subjective_sleep ?? "нет данных"}/10</Text><Text style={styles.note}>Стресс · {todayData.checkin?.stress ?? "нет данных"}/10  |  Восстановление · {todayData.checkin?.recovery ?? "нет данных"}/10</Text></View>
        <View style={styles.focusCard}><Text style={styles.focusTitle}>Фокус дня</Text><Text style={styles.focusText}>{todayData.checkin && Number(todayData.checkin.recovery)<5 ? "Сделай акцент на восстановлении: спокойная прогулка, умеренная нагрузка и регулярный сон." : todayData.checkin && Number(todayData.checkin.energy)>=7 ? "Энергия хорошая по самооценке. Планируй активность с учётом самочувствия и обычной нагрузки." : "Заполни ежедневный check-in и добавь движение, питание и сон — так появится более полная картина."}</Text></View>
        <Text style={styles.section}>Тренды за неделю</Text>
        <View style={styles.item}><Text style={styles.itemText}>{weeklyTrends?.summary || "Нужно больше регулярных записей, чтобы увидеть недельные тенденции."}</Text><Text style={styles.note}>Тренды и связи между показателями не доказывают причинность. Интерпретируй с учётом контекста и при необходимости обсуждай с врачом.</Text></View>
        <Text style={styles.section}>Сегодняшние данные</Text>
        {todayData.metrics?.length ? todayData.metrics.map((m:any,i:number)=><View key={i} style={styles.item}><Text style={styles.itemText}>{m.metric_type}: {m.value} {m.unit}</Text><Text style={styles.note}>Источник: {m.source} · качество: {m.quality}</Text></View>) : <View style={styles.focusCard}><Text style={styles.focusTitle}>Пока нет измерений</Text><Text style={styles.focusText}>Заполни профиль и дневник самочувствия. Метрики появятся после ручного ввода или подключения источника.</Text></View>}
        <Text style={styles.section}>Дневник самочувствия · шкала 1–10</Text>
        <Field label="Энергия" value={checkin.energy} onChangeText={(v:string)=>setCheckin({...checkin,energy:v})}/>
        <Field label="Настроение" value={checkin.mood} onChangeText={(v:string)=>setCheckin({...checkin,mood:v})}/>
        <Field label="Стресс (1 низкий — 10 высокий)" value={checkin.stress} onChangeText={(v:string)=>setCheckin({...checkin,stress:v})}/>
        <Field label="Субъективное качество сна" value={checkin.subjective_sleep} onChangeText={(v:string)=>setCheckin({...checkin,subjective_sleep:v})}/>
        <Field label="Восстановление" value={checkin.recovery} onChangeText={(v:string)=>setCheckin({...checkin,recovery:v})}/>
        <Field label="Комментарий к самочувствию" value={checkin.notes} onChangeText={(v:string)=>setCheckin({...checkin,notes:v})}/>
        <Button label="Сохранить самочувствие" onPress={saveDailyCheckin)}

        <Text style={styles.section}>Сегодняшний фокус</Text><View style={styles.focusCard}><Text style={styles.focusTitle}>Движение и восстановление</Text><Text style={styles.focusText}>Запланируй тренировку по самочувствию и оставь время на восстановление.</Text></View>
        <Text style={styles.section}>Быстро добавить событие</Text><Field label="Название" value={eventTitle} onChangeText={setEventTitle} placeholder="Например: прогулка, встреча, хорошее настроение"/><Field label="Заметка (необязательно)" value={eventBody} onChangeText={setEventBody} placeholder="Что произошло и как себя чувствовал?"/><Button label="＋ Сохранить в дневник" onPress={saveEvent}/>
        <Text style={styles.section}>Последние записи</Text>{events.slice(0,10).map((e:any,i:number)=><View key={e.id || i} style={styles.item}><Text style={styles.itemText}>{e.title}</Text>{e.body ? <Text style={styles.note}>{e.body}</Text> : null}<View style={{flexDirection:"row",flexWrap:"wrap"}}><Button label="Редактировать" onPress={()=>{setEditEventId(e.id);setEditEventTitle(e.title||"");setEditEventBody(e.body||"");setEditEventMood(e.mood||"neutral");}}/><Button label="Удалить" onPress={()=>deleteEvent(e)}/></View>{editEventId===e.id&&<View><Field label="Название" value={editEventTitle} onChangeText={setEditEventTitle}/><Field label="Текст" value={editEventBody} onChangeText={setEditEventBody}/><Field label="Настроение" value={editEventMood} onChangeText={setEditEventMood}/><Button label="Сохранить изменения" onPress={saveEventEdit}/><Button label="Отмена" onPress={()=>setEditEventId(null)}/></View>}</View>)}
        <Text style={styles.note}>Главный экран показывает только сохранённые данные. Подключения Garmin и других устройств пока нет.</Text>
      </>}
      {tab === "profile" && <>
        <Text style={styles.section}>Профиль активного долголетия</Text>
        <Field label="Имя или обращение (необязательно)" value={profile.display_name} onChangeText={(v:string)=>setProfile({...profile,display_name:v})}/>
        <Field label="Год рождения" value={profile.birth_year} onChangeText={(v:string)=>setProfile({...profile,birth_year:v})}/>
        <Field label="Рост, см" value={profile.height_cm} onChangeText={(v:string)=>setProfile({...profile,height_cm:v})}/>
        <Field label="Уровень активности" value={profile.activity_level} onChangeText={(v:string)=>setProfile({...profile,activity_level:v})} placeholder="Например: умеренно активный"/>
        <Field label="Обычный режим сна" value={profile.sleep_schedule} onChangeText={(v:string)=>setProfile({...profile,sleep_schedule:v})} placeholder="Например: 23:00–07:00"/>
        <Field label="Цели (список через запятую)" value={(profile.goals || []).join(", ")} onChangeText={(v:string)=>setProfile({...profile,goals:v.split(",").map((x:string)=>x.trim()).filter(Boolean)})}/>
        <Button label="Сохранить профиль" onPress={saveLongevityProfile}/>
        <Text style={styles.note}>Пока используется временный demo-user ID. Перед публикацией нужна полноценная авторизация и разграничение доступа.</Text>
      </>}
      {tab === "goals" && <>
        <Text style={styles.section}>Добавить цель</Text>
        <Field label="Тип цели (weight, body_fat, muscle, waist, calories, sleep, activity)" value={goalType} onChangeText={setGoalType} />
        <Field label="Целевое значение" value={goalValue} onChangeText={setGoalValue} />
        <Field label="Единица измерения" value={goalUnit} onChangeText={setGoalUnit} />
        <Field label="Дата достижения (YYYY-MM-DD, необязательно)" value={goalDate} onChangeText={setGoalDate} />
        <Field label="Комментарий" value={goalNotes} onChangeText={setGoalNotes} />
        <Button label="Сохранить цель" onPress={saveGoal} />
        <Text style={styles.section}>Мои цели</Text>
        {goals.map(g => <View key={g.id} style={styles.item}><Text style={styles.itemText}>{g.goal_type}: {g.target_value} {g.unit}{g.target_date ? ` • до ${g.target_date}` : ""}</Text><Button label="Удалить" onPress={() => deleteGoal(g.id)} /></View>)}
      </>}
      {tab === "nutrition" && <>
        <Text style={styles.section}>Профиль питания</Text>
        <Field label="Кухни мира (через запятую)" value={cuisines} onChangeText={setCuisines} />
        <Field label="Приёмов пищи в день" value={meals} onChangeText={setMeals} />
        <Field label="Калории в день" value={calories} onChangeText={setCalories} />
        <Field label="Белки, г/день" value={protein} onChangeText={setProtein} />
        <Field label="Жиры, г/день" value={fat} onChangeText={setFat} />
        <Field label="Углеводы, г/день" value={carbs} onChangeText={setCarbs} />
        <Field label="Бюджет на день" value={budget} onChangeText={setBudget} />
        <Field label="Предпочтения и комментарии" value={nutritionNotes} onChangeText={setNutritionNotes} />
        <Button label="Сохранить профиль питания" onPress={saveProfile} />
      </>}
      {tab === "reminders" && <>
        <Text style={styles.section}>Уведомления и напоминания</Text>
        <Text style={styles.note}>Напоминания помогают поддерживать привычки и регулярный check-in. Уведомления планируются локально на устройстве; для синхронизации расписаний между устройствами потребуется отдельная серверная push-система.</Text>
        <Field label="Название" value={reminderTitle} onChangeText={setReminderTitle} />
        <Field label="Текст уведомления" value={reminderMessage} onChangeText={setReminderMessage} />
        <Field label="Время (ЧЧ:ММ)" value={reminderTime} onChangeText={setReminderTime} />
        <Field label="Категория: habit / training / nutrition / checkup / general" value={reminderType} onChangeText={setReminderType} />
        <Field label="Дни недели (0=Пн ... 6=Вс; через запятую)" value={reminderDays} onChangeText={setReminderDays} />
        <Field label="Отложить на минут" value={snoozeMinutes} onChangeText={setSnoozeMinutes} />
        <Button label="Создать напоминание" onPress={createReminder} />
        {reminders.map((r:any) => <View style={styles.item} key={r.id}>
          <Text style={styles.itemText}>{r.reminder_time} · {r.title}</Text>
          <Text style={styles.note}>{r.message || "Без дополнительного текста"} · {r.reminder_type} · {r.enabled ? "Активно" : "Выключено"}</Text>
          <Button label={`Отложить на ${r.snooze_minutes || 10} мин`} onPress={() => snoozeReminder(r)} />\n          <Button label={r.enabled ? "Выключить" : "Включить"} onPress={async () => { try { await request(`/api/longevity/reminders/${r.id}`, "PATCH", { ...r, enabled: !r.enabled }); await load(); } catch { Alert.alert("Ошибка", "Не удалось изменить напоминание."); } }} />
          <Button label="Удалить" onPress={() => Alert.alert("Удалить напоминание?", r.title, [{text:"Отмена"}, {text:"Удалить", style:"destructive", onPress: async () => { try { await request(`/api/longevity/reminders/${r.id}`, "DELETE"); await load(); } catch { Alert.alert("Ошибка", "Не удалось удалить напоминание."); } }}])} />
        </View>)}
      </>}
      {tab === "food" && <>
        <Text style={styles.section}>Дневник питания</Text>
        <View style={styles.scoreCard}><Text style={styles.scoreLabel}>СЕГОДНЯ · ОЦЕНКА ПО ВВЕДЁННЫМ ДАННЫМ</Text>
          <Text style={styles.scoreCaption}>Калории: {foodSummary.calories ?? 0} ккал</Text>
          <Text style={styles.scoreCaption}>Белки: {foodSummary.protein_g ?? 0} г · Жиры: {foodSummary.fat_g ?? 0} г · Углеводы: {foodSummary.carbs_g ?? 0} г</Text>
        </View>
        <Button label={photoBusy ? "Анализ фото…" : "📷 Распознать еду по фото"} onPress={pickFoodPhoto}/>
        {photoCandidate && <View style={styles.focusCard}><Text style={styles.focusTitle}>Проверь AI-оценку перед сохранением</Text><Text style={styles.focusText}>Уверенность модели: {Math.round((photoCandidate.confidence||0)*100)}% · {photoCandidate.provider}/{photoCandidate.model}</Text><Text style={styles.note}>{(photoCandidate.caveats||[]).join(" ")}</Text><Button label="Сохранить проверенную оценку в дневник" onPress={savePhotoReviewed}/><Button label="Отменить оценку" onPress={()=>setPhotoCandidate(null)}/></View>}<Field label="Продукт / блюдо" value={foodName} onChangeText={setFoodName} />
        <Field label="Приём пищи (breakfast/lunch/dinner/snack)" value={foodMeal} onChangeText={setFoodMeal} />
        <Field label="Порция, г" value={foodPortion} onChangeText={setFoodPortion} />
        <Field label="Калории, ккал" value={foodKcal} onChangeText={setFoodKcal} />
        <Field label="Белки, г" value={foodProtein} onChangeText={setFoodProtein} />
        <Field label="Жиры, г" value={foodFat} onChangeText={setFoodFat} />
        <Field label="Углеводы, г" value={foodCarbs} onChangeText={setFoodCarbs} />
        <Button label="Добавить в дневник" onPress={addFoodDiary} />
        <Text style={styles.note}>Значения КЖБУ вводятся вручную. Фото-распознавание и автоматическая оценка порции будут подключены отдельным этапом.</Text>
        {foodDiary.map((f:any) => <View style={styles.item} key={f.id}><Text style={styles.itemText}>{f.food_name} · {f.portion_g} г</Text><Text style={styles.note}>{f.calories} ккал · Б {f.protein_g} / Ж {f.fat_g} / У {f.carbs_g} г · {f.meal_type}</Text><View style={{flexDirection:"row",flexWrap:"wrap"}}><Button label="Редактировать" onPress={()=>{setEditFoodId(f.id);setEditFoodName(f.food_name||f.name||"");setEditFoodKcal(String(f.calories||0));setEditFoodProtein(String(f.protein_g||0));setEditFoodFat(String(f.fat_g||0));setEditFoodCarbs(String(f.carbs_g||0));}}/><Button label="Удалить" onPress={()=>deleteFood(f)}/></View>{editFoodId===f.id&&<View><Field label="Название" value={editFoodName} onChangeText={setEditFoodName}/><Field label="Калории" value={editFoodKcal} onChangeText={setEditFoodKcal}/><Field label="Белки" value={editFoodProtein} onChangeText={setEditFoodProtein}/><Field label="Жиры" value={editFoodFat} onChangeText={setEditFoodFat}/><Field label="Углеводы" value={editFoodCarbs} onChangeText={setEditFoodCarbs}/><Button label="Сохранить изменения" onPress={saveFoodEdit}/><Button label="Отмена" onPress={()=>setEditFoodId(null)}/></View>}</View>)}
      </>}
      {tab === "restrictions" && <>
        <Text style={styles.section}>Ограничения и рекомендации</Text>
        <Field label="Исключаемые продукты (через запятую)" value={excluded} onChangeText={setExcluded} />
        <Field label="Аллергии" value={allergies} onChangeText={setAllergies} />
        <Field label="Непереносимости" value={intolerances} onChangeText={setIntolerances} />
        <Field label="Тип питания" value={pattern} onChangeText={setPattern} />
        <Field label="Рекомендации врача (текст)" value={doctorText} onChangeText={setDoctorText} />
        <Text style={styles.note}>Приложение помогает учитывать рекомендации врача, но не ставит диагнозы и не назначает лечебные диеты.</Text>
        <Button label="Сохранить ограничения" onPress={saveRestrictions} />
      </>}
    </ScrollView>
  </SafeAreaView>;
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#F3F7F5" },
  dayHero: { backgroundColor: "#E2F3EA", borderRadius: 18, padding: 17, marginBottom: 12 },
  dayGreeting: { color: "#397363", fontSize: 11, fontWeight: "700", letterSpacing: 1 },
  dayTitle: { color: "#073F35", fontSize: 22, fontWeight: "800", marginTop: 6 },
  dayHint: { color: "#54736A", fontSize: 12, marginTop: 5, lineHeight: 18 },
  scoreCard: { backgroundColor: "#075B4B", borderRadius: 20, padding: 18, marginBottom: 12 },
  scoreLabel: { color: "#BFE7D5", fontSize: 11, fontWeight: "700", letterSpacing: 1 },
  scoreValue: { color: "#FFFFFF", fontSize: 48, fontWeight: "800", marginTop: 3 },
  scorePercent: { fontSize: 25 },
  scoreCaption: { color: "#D5F1E5", fontSize: 12 },
  scoreTrack: { height: 7, backgroundColor: "#397C68", borderRadius: 8, marginTop: 13, overflow: "hidden" },
  scoreFill: { width: "82%", height: 7, backgroundColor: "#8BE39A", borderRadius: 8 },
  metricsGrid: { flexDirection: "row", flexWrap: "wrap", justifyContent: "space-between", marginBottom: 8 },
  metric: { width: "48%", backgroundColor: "#FFFFFF", borderRadius: 15, padding: 14, marginBottom: 9, borderColor: "#E2ECE6", borderWidth: 1 },
  metricIcon: { color: "#087653", fontSize: 20 },
  metricValue: { color: "#073F35", fontSize: 17, fontWeight: "700", marginTop: 6 },
  metricLabel: { color: "#667C73", fontSize: 12, marginTop: 3 },
  focusCard: { backgroundColor: "#FFFFFF", borderRadius: 15, padding: 15, borderLeftWidth: 4, borderLeftColor: "#56B87A", marginBottom: 10 },
  focusTitle: { color: "#073F35", fontSize: 15, fontWeight: "700" },
  focusText: { color: "#667085", fontSize: 12, lineHeight: 18, marginTop: 5 },
  brandRow: { flexDirection: "row", alignItems: "center", paddingHorizontal: 18, paddingTop: 12, marginBottom: 12 },
  brandMark: { width: 48, height: 48, borderRadius: 15, backgroundColor: "#075B4B", alignItems: "center", justifyContent: "center", marginRight: 12, overflow: "hidden" },
  brandV: { color: "#FFFFFF", fontSize: 31, fontWeight: "800", lineHeight: 40 },
  brandLeaf: { position: "absolute", right: 7, top: 3, color: "#7BE17A", fontSize: 12 },
  title: { fontSize: 28, fontWeight: "700", color: "#073F35", letterSpacing: 0.3 },
  subtitle: { color: "#5C746D", fontSize: 11, marginTop: 1 },
  welcomeCard: { backgroundColor: "#075B4B", borderRadius: 18, padding: 16, marginHorizontal: 14, marginBottom: 14 },
  welcomeTitle: { color: "#FFFFFF", fontWeight: "700", fontSize: 16 },
  welcomeText: { color: "#D5F1E5", fontSize: 12, marginTop: 5 },
  tabs: { flexDirection: "row", marginHorizontal: 12, backgroundColor: "#DDE9E3", borderRadius: 14, padding: 4 },
  tab: { flex: 1, padding: 10, alignItems: "center", borderRadius: 9 },
  activeTab: { backgroundColor: "#FFFFFF", shadowColor: "#075B4B", shadowOpacity: 0.08, shadowRadius: 4, elevation: 1 },
  tabText: { color: "#245449", fontWeight: "600" },
  content: { padding: 16, paddingBottom: 36 },
  section: { fontSize: 20, fontWeight: "700", marginTop: 12, marginBottom: 12, color: "#073F35" },
  field: { marginBottom: 12 },
  label: { fontSize: 13, color: "#475467", marginBottom: 5 },
  input: { backgroundColor: "#FFFFFF", borderColor: "#D0D5DD", borderWidth: 1, borderRadius: 10, paddingHorizontal: 12, paddingVertical: 11, color: "#101828" },
  button: { backgroundColor: "#087653", borderRadius: 12, padding: 13, alignItems: "center", marginVertical: 6 },
  buttonText: { color: "#FFFFFF", fontWeight: "600" },
  item: { backgroundColor: "#FFFFFF", borderRadius: 14, padding: 14, marginVertical: 6, borderWidth: 1, borderColor: "#E2ECE6" },
  itemText: { fontSize: 15, color: "#24364B", marginBottom: 4 },
  note: { color: "#667085", fontSize: 12, marginVertical: 10, lineHeight: 18 }
});
