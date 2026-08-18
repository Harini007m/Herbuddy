import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:path_provider/path_provider.dart';
import 'package:open_file/open_file.dart';

const String baseUrl = 'http://172.16.52.139:8000';

void main() {
  runApp(const HerbuddyApp());
}

class HerbuddyApp extends StatelessWidget {
  const HerbuddyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'HERBUDDY',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        scaffoldBackgroundColor: const Color(0xFFFAF7F4),
        primaryColor: const Color(0xFF5B4A8A),
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF5B4A8A),
          primary: const Color(0xFF5B4A8A),
        ),
        fontFamily: 'Inter',
        useMaterial3: true,
      ),
      home: const AuthGate(),
    );
  }
}

// --- AUTH GATE & SCREEN ---
class AuthGate extends StatefulWidget {
  const AuthGate({super.key});
  @override
  State<AuthGate> createState() => _AuthGateState();
}

class _AuthGateState extends State<AuthGate> {
  bool _isLoading = true;
  String? _token;

  @override
  void initState() {
    super.initState();
    _checkAuth();
  }

  Future<void> _checkAuth() async {
    final prefs = await SharedPreferences.getInstance();
    setState(() {
      _token = prefs.getString('token');
      _isLoading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A))));
    }
    if (_token == null) return const AuthScreen();
    return const MainNavigationShell();
  }
}

// --- AUTH SCREEN ---
class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key});
  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> {
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _isLogin = true;
  bool _loading = false;
  String _error = '';

  Future<void> _submit() async {
    setState(() { _error = ''; _loading = true; });
    final email = _emailController.text.trim();
    final password = _passwordController.text.trim();
    try {
      if (_isLogin) {
        final response = await http.post(
          Uri.parse('$baseUrl/auth/login'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'email': email, 'password': password}),
        );
        if (response.statusCode == 200) {
          final data = jsonDecode(response.body);
          final prefs = await SharedPreferences.getInstance();
          await prefs.setString('token', data['access_token']);
          await prefs.setString('user_id', data['user_id']);
          if (mounted) {
            Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => const MainNavigationShell()));
          }
        } else {
          final err = jsonDecode(response.body);
          setState(() { _error = err['detail'] ?? 'Login failed'; });
        }
      } else {
        final regRes = await http.post(
          Uri.parse('$baseUrl/auth/register'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'email': email, 'password': password}),
        );
        if (regRes.statusCode == 201) {
          final loginRes = await http.post(
            Uri.parse('$baseUrl/auth/login'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'email': email, 'password': password}),
          );
          if (loginRes.statusCode == 200) {
            final data = jsonDecode(loginRes.body);
            final prefs = await SharedPreferences.getInstance();
            await prefs.setString('token', data['access_token']);
            await prefs.setString('user_id', data['user_id']);
            if (mounted) {
              Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => const OnboardingScreen()));
            }
          }
        } else {
          final err = jsonDecode(regRes.body);
          setState(() { _error = err['detail'] ?? 'Registration failed'; });
        }
      }
    } catch (e) {
      setState(() { _error = 'Connection failed. Is the backend running at $baseUrl?'; });
    } finally {
      setState(() { _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Text('HERBUDDY', style: TextStyle(fontFamily: 'Fraunces', fontSize: 36, fontWeight: FontWeight.w500, color: Color(0xFF5B4A8A))),
              const SizedBox(height: 8),
              const Text('AI-Powered Women\'s Health Companion', textAlign: TextAlign.center, style: TextStyle(color: Color(0xFF6E655D))),
              const SizedBox(height: 40),
              Card(
                color: Colors.white,
                elevation: 0,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16), side: const BorderSide(color: Color(0xFFE7E0D9))),
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    children: [
                      Text(_isLogin ? 'Welcome Back' : 'Create Account', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w600)),
                      const SizedBox(height: 20),
                      TextField(controller: _emailController, decoration: const InputDecoration(labelText: 'Email Address', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))))),
                      const SizedBox(height: 16),
                      TextField(controller: _passwordController, obscureText: true, decoration: const InputDecoration(labelText: 'Password', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))))),
                      if (_error.isNotEmpty) ...[
                        const SizedBox(height: 12),
                        Text(_error, style: const TextStyle(color: Color(0xFFB0524A), fontSize: 13)),
                      ],
                      const SizedBox(height: 20),
                      ElevatedButton(
                        onPressed: _loading ? null : _submit,
                        style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white, minimumSize: const Size.fromHeight(50), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12))),
                        child: _loading ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : Text(_isLogin ? 'Sign In' : 'Sign Up'),
                      ),
                      const SizedBox(height: 16),
                      TextButton(
                        onPressed: () => setState(() { _isLogin = !_isLogin; _error = ''; }),
                        child: Text(_isLogin ? 'Don\'t have an account? Sign Up' : 'Already have an account? Sign In', style: const TextStyle(color: Color(0xFF5B4A8A))),
                      )
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// --- ONBOARDING SCREEN ---
class OnboardingScreen extends StatefulWidget {
  const OnboardingScreen({super.key});
  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  final _ageController = TextEditingController();
  final _cycleController = TextEditingController(text: '28');
  final _periodController = TextEditingController(text: '5');
  bool _saving = false;

  Future<void> _save() async {
    setState(() { _saving = true; });
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final response = await http.put(
        Uri.parse('$baseUrl/auth/profile'),
        headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $token'},
        body: jsonEncode({'age': int.tryParse(_ageController.text), 'average_cycle_length': int.tryParse(_cycleController.text), 'average_period_length': int.tryParse(_periodController.text), 'known_conditions': [], 'health_goals': []}),
      );
      if (response.statusCode == 200 && mounted) {
        Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => const MainNavigationShell()));
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Failed to save profile')));
    } finally {
      setState(() { _saving = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Customize HERBUDDY')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            const Text('Customize your cycle parameters to help us configure predictions and insights.', style: TextStyle(color: Color(0xFF6E655D))),
            const SizedBox(height: 24),
            TextField(controller: _ageController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Your Age (optional)', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))))),
            const SizedBox(height: 16),
            TextField(controller: _cycleController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Average Cycle Length (days)', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))))),
            const SizedBox(height: 16),
            TextField(controller: _periodController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Average Period Length (days)', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))))),
            const SizedBox(height: 32),
            ElevatedButton(
              onPressed: _saving ? null : _save,
              style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white, minimumSize: const Size.fromHeight(50), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12))),
              child: const Text('Complete Setup'),
            ),
          ],
        ),
      ),
    );
  }
}

// --- PHASE ARC PAINTER ---
class PhaseArcPainter extends CustomPainter {
  final double progress;
  final Color activeColor;
  PhaseArcPainter({required this.progress, required this.activeColor});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = min(size.width / 2, size.height / 2) - 8;
    final paintBg = Paint()..color = const Color(0xFFE7E0D9)..strokeWidth = 6..style = PaintingStyle.stroke..strokeCap = StrokeCap.round;
    final paintActive = Paint()..color = activeColor..strokeWidth = 8..style = PaintingStyle.stroke..strokeCap = StrokeCap.round;
    const startAngle = 150 * pi / 180;
    const sweepAngle = 240 * pi / 180;
    canvas.drawArc(Rect.fromCircle(center: center, radius: radius), startAngle, sweepAngle, false, paintBg);
    canvas.drawArc(Rect.fromCircle(center: center, radius: radius), startAngle, sweepAngle * progress, false, paintActive);
  }

  @override
  bool shouldRepaint(covariant PhaseArcPainter oldDelegate) => oldDelegate.progress != progress || oldDelegate.activeColor != activeColor;
}

// --- MAIN NAVIGATION ---
class MainNavigationShell extends StatefulWidget {
  const MainNavigationShell({super.key});
  @override
  State<MainNavigationShell> createState() => _MainNavigationShellState();
}

class _MainNavigationShellState extends State<MainNavigationShell> {
  int _currentIndex = 0;
  final List<Widget> _screens = [
    const HomeScreen(),
    const TrackScreen(),
    const AssistantScreen(),
    const InsightsScreen(),
    const ReportsScreen(),
    const ProfileScreen(),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(child: _screens[_currentIndex]),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        type: BottomNavigationBarType.fixed,
        selectedItemColor: const Color(0xFF5B4A8A),
        unselectedItemColor: const Color(0xFF6E655D),
        backgroundColor: Colors.white,
        onTap: (index) => setState(() => _currentIndex = index),
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.home), label: 'Home'),
          BottomNavigationBarItem(icon: Icon(Icons.calendar_month), label: 'Track'),
          BottomNavigationBarItem(icon: Icon(Icons.chat_bubble), label: 'Assistant'),
          BottomNavigationBarItem(icon: Icon(Icons.bar_chart), label: 'Insights'),
          BottomNavigationBarItem(icon: Icon(Icons.picture_as_pdf), label: 'Reports'),
          BottomNavigationBarItem(icon: Icon(Icons.person), label: 'Profile'),
        ],
      ),
    );
  }
}

// --- SCREEN 1: HOME ---
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  Map<String, dynamic>? _prediction;
  bool _loading = true;

  @override
  void initState() { super.initState(); _loadPrediction(); }

  Future<void> _loadPrediction() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.get(Uri.parse('$baseUrl/cycles/prediction'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) setState(() { _prediction = jsonDecode(res.body); });
    } catch (e) {
      // offline fallback
    } finally {
      setState(() { _loading = false; });
    }
  }

  Color _getPhaseColor(String phase) {
    switch (phase.toLowerCase()) {
      case 'menstrual': return const Color(0xFFB0524A);
      case 'follicular': return const Color(0xFFA8A15C);
      case 'ovulatory': return const Color(0xFF4F8A7B);
      case 'luteal': return const Color(0xFF7A6A9E);
      default: return const Color(0xFFE7E0D9);
    }
  }

  String _getPhaseTip(String phase) {
    switch (phase.toLowerCase()) {
      case 'menstrual': return 'Rest and stay warm. Gentle movement like yoga or walking can ease cramps. Track your flow and any symptoms today.';
      case 'follicular': return 'Energy is rising! Great time for new projects, exercise, and social activities. Your body is preparing for ovulation.';
      case 'ovulatory': return 'Peak energy and communication skills. You may feel more confident — lean into it. Stay hydrated and track any mid-cycle symptoms.';
      case 'luteal': return 'Energy may dip and cravings can increase. Prioritise sleep, magnesium-rich foods, and gentle exercise. Log any PMS symptoms.';
      default: return 'Stay hydrated and rest properly today. Log any symptoms to help build early awareness predictions.';
    }
  }

  String _getPhaseEmoji(String phase) {
    switch (phase.toLowerCase()) {
      case 'menstrual': return '🌑';
      case 'follicular': return '🌱';
      case 'ovulatory': return '🌕';
      case 'luteal': return '🍂';
      default: return '✨';
    }
  }

  Map<String, dynamic> _getFoodData(String phase) {
    switch (phase.toLowerCase()) {
      case 'menstrual':
        return {
          'title': 'Menstrual Phase Nutrition',
          'subtitle': 'Replenish & Restore',
          'why': 'Your body is losing iron and needs anti-inflammatory support. Focus on warming, nourishing foods that replenish what is lost and ease cramping.',
          'nutrients': ['Iron', 'Magnesium', 'Omega-3', 'Vitamin C', 'Zinc'],
          'foods': [
            {'icon': '🥬', 'name': 'Spinach & Kale', 'reason': 'High in iron and magnesium — directly replaces what menstruation depletes'},
            {'icon': '🫘', 'name': 'Lentils & Chickpeas', 'reason': 'Plant-based iron source, paired with Vitamin C foods for better absorption'},
            {'icon': '🐟', 'name': 'Salmon & Sardines', 'reason': 'Omega-3 fatty acids reduce prostaglandins that cause cramps'},
            {'icon': '🍫', 'name': 'Dark Chocolate (70%+)', 'reason': 'Rich in magnesium which relaxes muscle spasms and lifts mood'},
            {'icon': '🫚', 'name': 'Ginger & Turmeric', 'reason': 'Natural anti-inflammatories — ginger tea can reduce cramp intensity'},
            {'icon': '🍊', 'name': 'Citrus Fruits', 'reason': 'Vitamin C boosts iron absorption from plant sources significantly'},
            {'icon': '🌰', 'name': 'Pumpkin Seeds', 'reason': 'High in zinc and magnesium — supports hormonal balance'},
          ],
          'avoid': ['Salty & processed foods (worsen bloating)', 'Caffeine (constricts blood vessels, worsens cramps)', 'Alcohol (depletes magnesium)', 'Refined sugar (causes energy crashes)'],
          'color': 0xFFB0524A,
        };
      case 'follicular':
        return {
          'title': 'Follicular Phase Nutrition',
          'subtitle': 'Energise & Build',
          'why': 'Estrogen is rising and your liver needs support to process it. Light, fresh foods fuel growing energy. This is your highest-tolerance phase — try new foods now.',
          'nutrients': ['Protein', 'Zinc', 'B Vitamins', 'Probiotics', 'Folate'],
          'foods': [
            {'icon': '🥚', 'name': 'Eggs', 'reason': 'Complete protein with B12 and choline — supports growing follicles'},
            {'icon': '🥦', 'name': 'Broccoli & Cauliflower', 'reason': 'Cruciferous vegetables support liver estrogen metabolism'},
            {'icon': '🫙', 'name': 'Yogurt & Kimchi', 'reason': 'Probiotics balance gut bacteria which affects estrogen circulation'},
            {'icon': '🫐', 'name': 'Berries', 'reason': 'Antioxidants protect developing follicles from oxidative stress'},
            {'icon': '🌿', 'name': 'Flaxseeds', 'reason': 'Lignans help balance estrogen — add to smoothies or oatmeal'},
            {'icon': '🥑', 'name': 'Avocado', 'reason': 'Healthy fats needed for hormone production and vitamin absorption'},
            {'icon': '🐟', 'name': 'Salmon & Mackerel', 'reason': 'Omega-3 and zinc support follicle development'},
          ],
          'avoid': ['Excessive sugar (disrupts insulin which affects hormones)', 'Heavy fried foods (burden liver)', 'Processed meats (inflammatory)'],
          'color': 0xFFA8A15C,
        };
      case 'ovulatory':
        return {
          'title': 'Ovulatory Phase Nutrition',
          'subtitle': 'Peak & Perform',
          'why': 'LH and estrogen are at their highest. Your body needs antioxidants to protect the egg and fiber to carry excess estrogen out. Peak energy means peak nutrition opportunity.',
          'nutrients': ['Zinc', 'Antioxidants', 'Fiber', 'Vitamin E', 'Selenium'],
          'foods': [
            {'icon': '🌽', 'name': 'Quinoa & Brown Rice', 'reason': 'Complex carbs sustain peak energy without blood sugar spikes'},
            {'icon': '🍅', 'name': 'Tomatoes & Red Peppers', 'reason': 'Lycopene and Vitamin C are powerful antioxidants for egg health'},
            {'icon': '🌰', 'name': 'Pumpkin Seeds', 'reason': 'Zinc is essential for ovulation — pumpkin seeds are the richest source'},
            {'icon': '🫐', 'name': 'Mixed Berries', 'reason': 'Anthocyanins protect egg DNA from oxidative stress during ovulation'},
            {'icon': '🥬', 'name': 'Leafy Greens', 'reason': 'Folate supports cell division during this critical window'},
            {'icon': '🫘', 'name': 'Edamame & Chickpeas', 'reason': 'High fiber helps clear excess estrogen through the digestive system'},
            {'icon': '🥜', 'name': 'Brazil Nuts', 'reason': 'Just 2 per day provides your full selenium requirement for thyroid health'},
          ],
          'avoid': ['Alcohol (interferes with LH surge)', 'Excess dairy (increases mucus)', 'Processed foods high in trans fats'],
          'color': 0xFF4F8A7B,
        };
      case 'luteal':
        return {
          'title': 'Luteal Phase Nutrition',
          'subtitle': 'Balance & Calm',
          'why': 'Progesterone is dominant and serotonin drops toward the end of this phase. Cravings for carbs are biological — your body needs serotonin precursors and blood sugar stability.',
          'nutrients': ['Magnesium', 'Calcium', 'Vitamin B6', 'Complex Carbs', 'Tryptophan'],
          'foods': [
            {'icon': '🍫', 'name': 'Dark Chocolate', 'reason': 'Magnesium relieves PMS tension and cramps; phenylethylamine boosts mood'},
            {'icon': '🍠', 'name': 'Sweet Potato', 'reason': 'Complex carbs raise serotonin slowly — reduces mood swings and cravings'},
            {'icon': '🌾', 'name': 'Oatmeal', 'reason': 'B6 and slow-release carbs stabilise blood sugar throughout the day'},
            {'icon': '🫘', 'name': 'Chickpeas & Lentils', 'reason': 'High in B6 which supports progesterone production and mood regulation'},
            {'icon': '🍌', 'name': 'Bananas', 'reason': 'Vitamin B6 and tryptophan — precursors to serotonin production'},
            {'icon': '🐄', 'name': 'Dairy & Leafy Greens', 'reason': 'Calcium reduces PMS severity by up to 48% according to research'},
            {'icon': '🥜', 'name': 'Almonds & Walnuts', 'reason': 'Magnesium and healthy fats reduce inflammation and breast tenderness'},
          ],
          'avoid': ['Caffeine (worsens anxiety and breast tenderness)', 'Alcohol (depletes B vitamins)', 'Excess salt (worsens bloating)', 'Refined sugar (blood sugar spikes worsen mood)'],
          'color': 0xFF7A6A9E,
        };
      default:
        return {
          'title': 'Daily Nutrition',
          'subtitle': 'General Wellness',
          'why': 'Start logging your cycle to get phase-specific food recommendations personalised to your hormonal needs.',
          'nutrients': ['Iron', 'Magnesium', 'Omega-3', 'Protein'],
          'foods': [
            {'icon': '🥬', 'name': 'Leafy Greens', 'reason': 'Iron, folate and magnesium for overall hormonal health'},
            {'icon': '🐟', 'name': 'Oily Fish', 'reason': 'Omega-3 reduces inflammation throughout the cycle'},
            {'icon': '🫐', 'name': 'Berries', 'reason': 'Antioxidants protect cells and support hormonal balance'},
          ],
          'avoid': ['Processed foods', 'Excess sugar', 'Alcohol'],
          'color': 0xFF5B4A8A,
        };
    }
  }

  void _showFoodDetail(BuildContext context, String phase) {
    final data = _getFoodData(phase);
    final color = Color(data['color'] as int);
    final foods = data['foods'] as List;
    final avoid = data['avoid'] as List;
    final nutrients = data['nutrients'] as List;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) => DraggableScrollableSheet(
        initialChildSize: 0.88,
        maxChildSize: 0.95,
        minChildSize: 0.5,
        builder: (_, controller) => Container(
          decoration: const BoxDecoration(
            color: Color(0xFFFAF7F4),
            borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
          ),
          child: ListView(
            controller: controller,
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 32),
            children: [
              const SizedBox(height: 12),
              Center(
                child: Container(
                  width: 40, height: 4,
                  decoration: BoxDecoration(color: const Color(0xFFE7E0D9), borderRadius: BorderRadius.circular(2)),
                ),
              ),
              const SizedBox(height: 20),
              Row(children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(color: color.withOpacity(0.12), borderRadius: BorderRadius.circular(12)),
                  child: Icon(Icons.restaurant_menu, color: color, size: 24),
                ),
                const SizedBox(width: 12),
                Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(data['title'] as String, style: const TextStyle(fontFamily: 'Fraunces', fontSize: 20, fontWeight: FontWeight.w500)),
                  Text(data['subtitle'] as String, style: TextStyle(color: color, fontSize: 13, fontWeight: FontWeight.w600)),
                ]),
              ]),
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(color: color.withOpacity(0.07), borderRadius: BorderRadius.circular(12)),
                child: Text(data['why'] as String, style: const TextStyle(fontSize: 13, color: Color(0xFF4A4540), height: 1.5)),
              ),
              const SizedBox(height: 20),
              const Text('Key Nutrients', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8, runSpacing: 6,
                children: nutrients.map((n) => Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(color: color.withOpacity(0.1), borderRadius: BorderRadius.circular(20)),
                  child: Text(n.toString(), style: TextStyle(color: color, fontWeight: FontWeight.w600, fontSize: 12)),
                )).toList(),
              ),
              const SizedBox(height: 20),
              const Text('Recommended Foods', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
              const SizedBox(height: 10),
              ...foods.map((f) => Container(
                margin: const EdgeInsets.only(bottom: 10),
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: const Color(0xFFE7E0D9)),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(f['icon'] as String, style: const TextStyle(fontSize: 28)),
                    const SizedBox(width: 12),
                    Expanded(child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(f['name'] as String, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                        const SizedBox(height: 3),
                        Text(f['reason'] as String, style: const TextStyle(color: Color(0xFF6E655D), fontSize: 12, height: 1.4)),
                      ],
                    )),
                  ],
                ),
              )),
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: const Color(0xFFFFF4F3),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: const Color(0xFFEDD5D3)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(children: [
                      Icon(Icons.not_interested, color: Color(0xFFB0524A), size: 16),
                      SizedBox(width: 6),
                      Text('Limit During This Phase', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 13, color: Color(0xFFB0524A))),
                    ]),
                    const SizedBox(height: 8),
                    ...avoid.map((a) => Padding(
                      padding: const EdgeInsets.only(bottom: 4),
                      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        const Text('• ', style: TextStyle(color: Color(0xFFB0524A))),
                        Expanded(child: Text(a.toString(), style: const TextStyle(fontSize: 12, color: Color(0xFF4A4540), height: 1.4))),
                      ]),
                    )),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A)));

    final hasPrediction = _prediction?['has_prediction'] ?? false;
    final phase = _prediction?['current_phase'] ?? 'menstrual';
    final day = _prediction?['current_day'] ?? 1;
    final avgLen = _prediction?['average_cycle_length'] ?? 28;
    final countdown = _prediction?['countdown'] ?? 0;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(20.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('HERBUDDY', style: TextStyle(fontFamily: 'Fraunces', fontSize: 28, color: Color(0xFF5B4A8A), fontWeight: FontWeight.w500)),
          const SizedBox(height: 20),
          Card(
            color: Colors.white,
            elevation: 0,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16), side: const BorderSide(color: Color(0xFFE7E0D9))),
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 24.0, horizontal: 16),
              child: Center(
                child: hasPrediction
                    ? Column(children: [
                        CustomPaint(
                          size: const Size(180, 180),
                          painter: PhaseArcPainter(progress: day / avgLen, activeColor: _getPhaseColor(phase)),
                          child: SizedBox(
                            height: 180, width: 180,
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const Text('CYCLE DAY', style: TextStyle(color: Color(0xFF6E655D), fontSize: 11)),
                                Text('$day', style: const TextStyle(fontFamily: 'IBM Plex Mono', fontSize: 38, fontWeight: FontWeight.w500)),
                                Container(
                                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                                  decoration: BoxDecoration(color: _getPhaseColor(phase).withOpacity(0.12), borderRadius: BorderRadius.circular(12)),
                                  child: Text(phase.toUpperCase(), style: TextStyle(color: _getPhaseColor(phase), fontWeight: FontWeight.w600, fontSize: 12)),
                                )
                              ],
                            ),
                          ),
                        ),
                        const SizedBox(height: 16),
                        Text('Next period in $countdown days', style: const TextStyle(fontWeight: FontWeight.w500, fontSize: 16)),
                      ])
                    : const Padding(
                        padding: EdgeInsets.all(20.0),
                        child: Text('No cycles logged yet. Navigate to the Track screen to add your period dates.', textAlign: TextAlign.center, style: TextStyle(color: Color(0xFF6E655D))),
                      ),
              ),
            ),
          ),
          const SizedBox(height: 20),
          Card(
            color: Colors.white,
            elevation: 0,
            margin: EdgeInsets.zero,
            shape: const RoundedRectangleBorder(side: BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.all(Radius.circular(16))),
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(children: [
                    Text(_getPhaseEmoji(phase), style: const TextStyle(fontSize: 20)),
                    const SizedBox(width: 8),
                    const Text('Daily Wellness Suggestion', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
                  ]),
                  const SizedBox(height: 8),
                  Text(_getPhaseTip(phase), style: const TextStyle(color: Color(0xFF6E655D), fontSize: 13)),
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),
          // --- DAILY FOOD INTAKE CARD (clickable) ---
          GestureDetector(
            onTap: () => _showFoodDetail(context, phase),
            child: Card(
              color: Colors.white,
              elevation: 0,
              margin: EdgeInsets.zero,
              shape: RoundedRectangleBorder(
                side: BorderSide(color: _getPhaseColor(phase).withOpacity(0.4)),
                borderRadius: const BorderRadius.all(Radius.circular(16)),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(10),
                      decoration: BoxDecoration(
                        color: _getPhaseColor(phase).withOpacity(0.1),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Icon(Icons.restaurant_menu, color: _getPhaseColor(phase), size: 22),
                    ),
                    const SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Daily Food Intake', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
                          const SizedBox(height: 3),
                          Text(
                            '${_getFoodData(phase)['subtitle']} · ${(_getFoodData(phase)['nutrients'] as List).take(3).join(', ')}',
                            style: const TextStyle(color: Color(0xFF6E655D), fontSize: 12),
                          ),
                        ],
                      ),
                    ),
                    Icon(Icons.chevron_right, color: _getPhaseColor(phase)),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

// --- SCREEN 2: TRACK ---
class TrackScreen extends StatefulWidget {
  const TrackScreen({super.key});
  @override
  State<TrackScreen> createState() => _TrackScreenState();
}

class _TrackScreenState extends State<TrackScreen> {
  List<dynamic> _cycles = [];
  bool _loading = true;

  @override
  void initState() { super.initState(); _loadCycles(); }

  Future<void> _loadCycles() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.get(Uri.parse('$baseUrl/cycles'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) setState(() { _cycles = jsonDecode(res.body); });
    } catch (e) {
      // error
    } finally {
      setState(() { _loading = false; });
    }
  }

  Future<void> _addCycle() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    final dateStr = DateTime.now().toIso8601String().split('T')[0];
    try {
      final res = await http.post(
        Uri.parse('$baseUrl/cycles'),
        headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $token'},
        body: jsonEncode({'start_date': dateStr, 'end_date': null, 'flow_intensity': 'medium', 'notes': ''}),
      );
      if (res.statusCode == 201) _loadCycles();
    } catch (e) {
      // error
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    return Padding(
      padding: const EdgeInsets.all(20.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Track Rhythms', style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500)),
              ElevatedButton(
                onPressed: _addCycle,
                style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white),
                child: const Text('+ Log Period'),
              )
            ],
          ),
          const SizedBox(height: 20),
          Expanded(
            child: _cycles.isEmpty
                ? const Center(child: Text('No cycles tracked yet.'))
                : ListView.builder(
                    itemCount: _cycles.length,
                    itemBuilder: (context, index) {
                      final item = _cycles[index];
                      return Card(
                        color: Colors.white, elevation: 0,
                        shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
                        child: ListTile(
                          title: Text('Start Date: ${item['start_date']}'),
                          subtitle: Text('Flow Intensity: ${item['flow_intensity'] ?? 'Medium'}'),
                          trailing: const Icon(Icons.circle, color: Color(0xFFB0524A)),
                        ),
                      );
                    },
                  ),
          ),
        ],
      ),
    );
  }
}

// --- SCREEN 3: ASSISTANT ---
class AssistantScreen extends StatefulWidget {
  const AssistantScreen({super.key});
  @override
  State<AssistantScreen> createState() => _AssistantScreenState();
}

class _AssistantScreenState extends State<AssistantScreen> {
  final List<Map<String, dynamic>> _messages = [];
  final _controller = TextEditingController();
  String? _conversationId;
  String? _recalledMemory;
  bool _loading = false;

  @override
  void initState() { super.initState(); _startChatSession(); _loadMemory(); }

  Future<void> _loadMemory() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.get(Uri.parse('$baseUrl/assistant/memory'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) {
        final data = jsonDecode(res.body);
        if (data['has_memory'] == true) setState(() { _recalledMemory = data['recalled_memory']; });
      }
    } catch (e) { /* silent */ }
  }

  Future<void> _startChatSession() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.get(Uri.parse('$baseUrl/assistant/conversations'), headers: {'Authorization': 'Bearer $token'});
      final List convs = jsonDecode(res.body);
      if (convs.isNotEmpty) {
        setState(() { _conversationId = convs[0]['id']; });
        _loadMessages(convs[0]['id']);
      } else {
        final createRes = await http.post(Uri.parse('$baseUrl/assistant/conversations'), headers: {'Authorization': 'Bearer $token'});
        final newConv = jsonDecode(createRes.body);
        setState(() { _conversationId = newConv['id']; });
      }
    } catch (e) { /* err */ }
  }

  Future<void> _loadMessages(String convId) async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.get(Uri.parse('$baseUrl/assistant/conversations/$convId/messages'), headers: {'Authorization': 'Bearer $token'});
      final List msgs = jsonDecode(res.body);
      setState(() {
        _messages.clear();
        for (var m in msgs) { _messages.add({'role': m['role'], 'content': m['content']}); }
      });
    } catch (e) { /* error */ }
  }

  Future<void> _sendMessage() async {
    final text = _controller.text.trim();
    if (text.isEmpty || _conversationId == null) return;
    _controller.clear();
    setState(() { _messages.add({'role': 'user', 'content': text}); _loading = true; });
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final res = await http.post(
        Uri.parse('$baseUrl/assistant/conversations/$_conversationId/messages'),
        headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $token'},
        body: jsonEncode({'content': text}),
      );
      if (res.statusCode == 200) {
        final data = jsonDecode(res.body);
        setState(() { _messages.add({'role': data['role'], 'content': data['content']}); });
      }
    } catch (e) { /* error */ } finally {
      setState(() { _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Container(
          padding: const EdgeInsets.all(16),
          decoration: const BoxDecoration(border: Border(bottom: BorderSide(color: Color(0xFFE7E0D9)))),
          child: const Row(children: [
            Icon(Icons.assistant, color: Color(0xFF5B4A8A)),
            SizedBox(width: 8),
            Text('Ask HERBUDDY', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 16)),
          ]),
        ),
        if (_recalledMemory != null)
          AnimatedSize(
            duration: const Duration(milliseconds: 300),
            child: Container(
              margin: const EdgeInsets.all(12),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              decoration: BoxDecoration(color: const Color(0xFFF4F0EA), borderRadius: BorderRadius.circular(12), border: Border.all(color: const Color(0xFFE7E0D9))),
              child: Row(children: [
                const Icon(Icons.history, color: Color(0xFF5B4A8A), size: 20),
                const SizedBox(width: 12),
                Expanded(child: Text(_recalledMemory!, style: const TextStyle(fontSize: 13, color: Color(0xFF5E554F), fontStyle: FontStyle.italic))),
                const SizedBox(width: 8),
                GestureDetector(onTap: () => setState(() { _recalledMemory = null; }), child: const Icon(Icons.close, color: Color(0xFF8C8076), size: 18)),
              ]),
            ),
          ),
        Expanded(
          child: _messages.isEmpty
              ? const Center(child: Text('Ask about symptoms or cycle phases.'))
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _messages.length,
                  itemBuilder: (context, index) {
                    final msg = _messages[index];
                    final isUser = msg['role'] == 'user';
                    final isSystemRedflag = msg['role'] == 'system_redflag';
                    return Align(
                      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
                      child: Container(
                        margin: const EdgeInsets.symmetric(vertical: 6),
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                        decoration: BoxDecoration(
                          color: isUser ? const Color(0xFF5B4A8A) : (isSystemRedflag ? const Color(0x18B0524A) : Colors.white),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: isSystemRedflag ? const Color(0xFFB0524A) : const Color(0xFFE7E0D9)),
                        ),
                        child: Text(msg['content'] ?? '', style: TextStyle(color: isUser ? Colors.white : Colors.black87, fontSize: 14)),
                      ),
                    );
                  },
                ),
        ),
        if (_loading) const Padding(padding: EdgeInsets.all(8.0), child: LinearProgressIndicator(color: Color(0xFF5B4A8A))),
        Padding(
          padding: const EdgeInsets.all(12.0),
          child: Row(children: [
            Expanded(child: TextField(controller: _controller, decoration: const InputDecoration(hintText: 'Type your message...', border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12)))))),
            const SizedBox(width: 8),
            IconButton(onPressed: _sendMessage, icon: const Icon(Icons.send, color: Color(0xFF5B4A8A))),
          ]),
        ),
      ],
    );
  }
}

// --- SCREEN 4: INSIGHTS (Risk + Patterns) ---
class InsightsScreen extends StatefulWidget {
  const InsightsScreen({super.key});
  @override
  State<InsightsScreen> createState() => _InsightsScreenState();
}

class _InsightsScreenState extends State<InsightsScreen> {
  List<dynamic> _risks = [];
  List<dynamic> _patterns = [];
  bool _loading = true;

  @override
  void initState() { super.initState(); _loadAll(); }

  Future<void> _loadAll() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');
    try {
      final riskRes = await http.get(Uri.parse('$baseUrl/risk-assessment'), headers: {'Authorization': 'Bearer $token'});
      final patternRes = await http.get(Uri.parse('$baseUrl/advanced/patterns'), headers: {'Authorization': 'Bearer $token'});
      setState(() {
        if (riskRes.statusCode == 200) _risks = jsonDecode(riskRes.body);
        if (patternRes.statusCode == 200) _patterns = jsonDecode(patternRes.body);
      });
    } catch (e) { /* error */ } finally {
      setState(() { _loading = false; });
    }
  }

  Color _getRiskColor(String band) {
    switch (band.toLowerCase()) {
      case 'low': return const Color(0xFF5C8A6E);
      case 'moderate': return const Color(0xFFB3893A);
      case 'elevated': return const Color(0xFFB0524A);
      default: return const Color(0xFF6E655D);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Health Insights', style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500)),
          const SizedBox(height: 4),
          const Text('Analytical screening — not a diagnosis. Share with your clinician.', style: TextStyle(color: Color(0xFF6E655D), fontSize: 12)),
          const SizedBox(height: 20),
          if (_risks.isNotEmpty) ...[
            const Text('Risk Assessment', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 16)),
            const SizedBox(height: 12),
            ..._risks.map((risk) {
              final title = risk['condition_type'].toString().replaceAll('_', ' ').toUpperCase();
              final band = risk['risk_band'].toString();
              final color = _getRiskColor(band);
              final factors = risk['contributing_factors'] as List? ?? [];
              return Card(
                color: Colors.white, elevation: 0,
                margin: const EdgeInsets.only(bottom: 16),
                shape: RoundedRectangleBorder(side: BorderSide(color: color.withOpacity(0.35)), borderRadius: BorderRadius.circular(16)),
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Expanded(child: Text(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15))),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                            decoration: BoxDecoration(color: color.withOpacity(0.12), borderRadius: BorderRadius.circular(8)),
                            child: Text(band.toUpperCase(), style: TextStyle(color: color, fontWeight: FontWeight.w700, fontSize: 12)),
                          ),
                        ],
                      ),
                      if (factors.isNotEmpty) ...[
                        const SizedBox(height: 12),
                        const Text('Contributing Factors', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Color(0xFF6E655D))),
                        const SizedBox(height: 6),
                        ...factors.map((f) {
                          final factorName = f['factor']?.toString() ?? '';
                          final weight = f['weight'] != null ? '${((f['weight'] as num) * 100).toStringAsFixed(0)}%' : null;
                          return Padding(
                            padding: const EdgeInsets.only(bottom: 4),
                            child: Row(children: [
                              Container(width: 6, height: 6, margin: const EdgeInsets.only(right: 8, top: 2), decoration: BoxDecoration(color: color, shape: BoxShape.circle)),
                              Expanded(child: Text(weight != null ? '$factorName — $weight' : factorName, style: const TextStyle(fontSize: 13, color: Color(0xFF4A4540)))),
                            ]),
                          );
                        }),
                      ],
                    ],
                  ),
                ),
              );
            }),
          ],
          if (_patterns.isNotEmpty) ...[
            const SizedBox(height: 8),
            const Text('Pattern Insights', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 16)),
            const SizedBox(height: 12),
            ..._patterns.map((p) => Card(
              color: Colors.white, elevation: 0,
              margin: const EdgeInsets.only(bottom: 12),
              shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(14)),
              child: Padding(
                padding: const EdgeInsets.all(14.0),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.insights, color: Color(0xFF7A6A9E), size: 20),
                    const SizedBox(width: 12),
                    Expanded(child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text((p['pattern_type'] ?? '').toString().replaceAll('_', ' ').toUpperCase(), style: const TextStyle(fontSize: 11, color: Color(0xFF7A6A9E), fontWeight: FontWeight.w600)),
                        const SizedBox(height: 4),
                        Text(p['description'] ?? '', style: const TextStyle(fontSize: 13, color: Color(0xFF4A4540))),
                        if (p['confidence'] != null) ...[
                          const SizedBox(height: 6),
                          Text('Confidence: ${((p['confidence'] as num) * 100).toStringAsFixed(0)}%', style: const TextStyle(fontSize: 11, color: Color(0xFF8C8076))),
                        ],
                      ],
                    )),
                  ],
                ),
              ),
            )),
          ],
          if (_risks.isEmpty && _patterns.isEmpty)
            const Center(child: Padding(
              padding: EdgeInsets.all(32.0),
              child: Text('Log at least 2 cycles and some symptoms to generate insights.', textAlign: TextAlign.center, style: TextStyle(color: Color(0xFF6E655D))),
            )),
        ],
      ),
    );
  }
}

// --- SCREEN 5: REPORTS ---
class ReportsScreen extends StatefulWidget {
  const ReportsScreen({super.key});
  @override
  State<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends State<ReportsScreen> {
  List<dynamic> _reports = [];
  bool _loading = true;
  bool _generating = false;
  String _selectedVariant = 'patient';

  @override
  void initState() { super.initState(); _loadReports(); }

  Future<String?> _getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('token');
  }

  Future<void> _loadReports() async {
    final token = await _getToken();
    try {
      final res = await http.get(Uri.parse('$baseUrl/reports'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) setState(() { _reports = jsonDecode(res.body); });
    } catch (e) { /* error */ } finally {
      setState(() { _loading = false; });
    }
  }

  Future<void> _generateReport() async {
    final token = await _getToken();
    final end = DateTime.now();
    final start = end.subtract(const Duration(days: 30));
    final startStr = start.toIso8601String().split('T')[0];
    final endStr = end.toIso8601String().split('T')[0];
    setState(() { _generating = true; });
    try {
      final res = await http.post(
        Uri.parse('$baseUrl/reports/generate?period_start=$startStr&period_end=$endStr&report_variant=$_selectedVariant'),
        headers: {'Authorization': 'Bearer $token'},
      );
      if (res.statusCode == 200) {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Report generated successfully!')));
        _loadReports();
      } else {
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Failed: ${res.statusCode}')));
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Error generating report')));
    } finally {
      setState(() { _generating = false; });
    }
  }

  Future<void> _downloadReport(String reportId, String? shareToken) async {
    final uri = shareToken != null && shareToken.isNotEmpty
        ? Uri.parse('$baseUrl/reports/$reportId/download?token=$shareToken')
        : Uri.parse('$baseUrl/reports/$reportId/download');
        
    try {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Downloading report...')),
        );
      }

      // Get the auth token
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('token');

      // Download file using HTTP GET with auth header
      final response = await http.get(
        uri,
        headers: token != null ? {'Authorization': 'Bearer $token'} : null,
      );
      
      if (response.statusCode == 200) {
        // Save file to application documents directory
        final dir = await getApplicationDocumentsDirectory();
        final file = File('${dir.path}/Herbuddy_Report_$reportId.pdf');
        await file.writeAsBytes(response.bodyBytes);
        
        // Open the file with the default PDF viewer
        final result = await OpenFile.open(file.path);
        
        if (result.type != ResultType.done && mounted) {
           ScaffoldMessenger.of(context).showSnackBar(
             SnackBar(content: Text('Downloaded, but could not open: ${result.message}')),
           );
        }
      } else {
        throw Exception('Server returned ${response.statusCode}');
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Download failed: $e')),
      );
    }
  }

  String _fmt(String? s) {
    if (s == null) return '';
    try { final d = DateTime.parse(s); return '${d.day}/${d.month}/${d.year}'; } catch (_) { return s; }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(20.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('Reports', style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500)),
          const SizedBox(height: 4),
          const Text('Generate and download your health PDF reports.', style: TextStyle(color: Color(0xFF6E655D), fontSize: 13)),
          const SizedBox(height: 20),
          Card(
            color: Colors.white, elevation: 0, margin: EdgeInsets.zero,
            shape: const RoundedRectangleBorder(side: BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.all(Radius.circular(14))),
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Generate New Report', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
                  const SizedBox(height: 4),
                  const Text('Covers the last 30 days of data.', style: TextStyle(color: Color(0xFF6E655D), fontSize: 12)),
                  const SizedBox(height: 12),
                  Row(children: [
                    const Text('Type: ', style: TextStyle(fontSize: 13)),
                    const SizedBox(width: 8),
                    ChoiceChip(label: const Text('Patient'), selected: _selectedVariant == 'patient', selectedColor: const Color(0xFF5B4A8A), labelStyle: TextStyle(color: _selectedVariant == 'patient' ? Colors.white : Colors.black87), onSelected: (_) => setState(() => _selectedVariant = 'patient')),
                    const SizedBox(width: 8),
                    ChoiceChip(label: const Text('Clinical'), selected: _selectedVariant == 'clinical', selectedColor: const Color(0xFF5B4A8A), labelStyle: TextStyle(color: _selectedVariant == 'clinical' ? Colors.white : Colors.black87), onSelected: (_) => setState(() => _selectedVariant = 'clinical')),
                  ]),
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton.icon(
                      onPressed: _generating ? null : _generateReport,
                      style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10))),
                      icon: _generating ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : const Icon(Icons.picture_as_pdf, size: 18),
                      label: Text(_generating ? 'Generating...' : 'Generate Report'),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 24),
          const Text('Past Reports', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 16)),
          const SizedBox(height: 12),
          if (_loading)
            const Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A)))
          else if (_reports.isEmpty)
            const Padding(padding: EdgeInsets.all(20.0), child: Text('No reports generated yet.', style: TextStyle(color: Color(0xFF6E655D))))
          else
            Expanded(
              child: ListView.builder(
                itemCount: _reports.length,
                itemBuilder: (context, index) {
                  final r = _reports[index];
                  final variant = (r['report_variant'] ?? 'patient').toString();
                  return Card(
                    color: Colors.white, elevation: 0,
                    margin: const EdgeInsets.only(bottom: 10),
                    shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
                    child: ListTile(
                      leading: Container(
                        padding: const EdgeInsets.all(8),
                        decoration: BoxDecoration(color: const Color(0xFF5B4A8A).withOpacity(0.1), borderRadius: BorderRadius.circular(8)),
                        child: const Icon(Icons.picture_as_pdf, color: Color(0xFF5B4A8A), size: 22),
                      ),
                      title: Text('${variant.toUpperCase()} Report', style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                      subtitle: Text('${_fmt(r['period_start'])} -> ${_fmt(r['period_end'])}\nGenerated: ${_fmt(r['generated_at']?.toString().split('T')[0])}', style: const TextStyle(fontSize: 12, color: Color(0xFF6E655D))),
                      isThreeLine: true,
                      trailing: IconButton(
                        icon: const Icon(Icons.download, color: Color(0xFF5B4A8A)),
                        tooltip: 'Download PDF',
                        onPressed: () => _downloadReport(r['id'], r['share_token']),
                      ),
                    ),
                  );
                },
              ),
            ),
        ],
      ),
    );
  }
}

// --- SCREEN 6: PROFILE ---
class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});
  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  Future<void> _logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
    await prefs.remove('user_id');
    if (mounted) Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => const AuthScreen()));
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('My Profile', style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500)),
          const SizedBox(height: 24),
          const Text('Health Data', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 14, color: Color(0xFF6E655D))),
          const SizedBox(height: 8),
          Card(
            color: Colors.white, elevation: 0,
            shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
            child: Column(children: [
              ListTile(
                leading: const Icon(Icons.science_outlined, color: Color(0xFF5B4A8A)),
                title: const Text('Lab Results'),
                subtitle: const Text('View & manage lab test values'),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const AdvancedDataScreen(initialTab: 0))),
              ),
              const Divider(height: 1, color: Color(0xFFE7E0D9)),
              ListTile(
                leading: const Icon(Icons.medication_outlined, color: Color(0xFF5B4A8A)),
                title: const Text('Medications & Supplements'),
                subtitle: const Text('View & manage medication logs'),
                trailing: const Icon(Icons.chevron_right),
                onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const AdvancedDataScreen(initialTab: 1))),
              ),
            ]),
          ),
          const SizedBox(height: 20),
          const Text('Account', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 14, color: Color(0xFF6E655D))),
          const SizedBox(height: 8),
          Card(
            color: Colors.white, elevation: 0,
            shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
            child: Column(children: [
              ListTile(
                leading: const Icon(Icons.privacy_tip_outlined),
                title: const Text('Export My Data'),
                subtitle: const Text('Download all your logs as JSON'),
                onTap: () async {
                  final prefs = await SharedPreferences.getInstance();
                  final token = prefs.getString('token');
                  try {
                    final res = await http.get(Uri.parse('$baseUrl/auth/export'), headers: {'Authorization': 'Bearer $token'});
                    if (res.statusCode == 200 && context.mounted) {
                      showDialog(context: context, builder: (ctx) => AlertDialog(
                        title: const Text('Data Export'),
                        content: const Text('Export complete. Your data includes all cycles, symptoms, labs, and medications.'),
                        actions: [TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('OK'))],
                      ));
                    }
                  } catch (_) {
                    if (context.mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Export failed. Check your connection.')));
                  }
                },
              ),
              const Divider(height: 1, color: Color(0xFFE7E0D9)),
              ListTile(
                leading: const Icon(Icons.logout, color: Color(0xFFB0524A)),
                title: const Text('Log Out', style: TextStyle(color: Color(0xFFB0524A))),
                onTap: _logout,
              ),
            ]),
          ),
        ],
      ),
    );
  }
}

// --- ADVANCED DATA SCREEN (Labs + Medications) ---
class AdvancedDataScreen extends StatefulWidget {
  final int initialTab;
  const AdvancedDataScreen({super.key, this.initialTab = 0});
  @override
  State<AdvancedDataScreen> createState() => _AdvancedDataScreenState();
}

class _AdvancedDataScreenState extends State<AdvancedDataScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<dynamic> _labs = [];
  List<dynamic> _meds = [];
  bool _loadingLabs = true;
  bool _loadingMeds = true;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this, initialIndex: widget.initialTab);
    _loadLabs();
    _loadMeds();
  }

  @override
  void dispose() { _tabController.dispose(); super.dispose(); }

  Future<String?> _getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('token');
  }

  Future<void> _loadLabs() async {
    final token = await _getToken();
    try {
      final res = await http.get(Uri.parse('$baseUrl/advanced/labs'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) setState(() { _labs = jsonDecode(res.body); });
    } catch (_) {} finally { setState(() { _loadingLabs = false; }); }
  }

  Future<void> _loadMeds() async {
    final token = await _getToken();
    try {
      final res = await http.get(Uri.parse('$baseUrl/advanced/medications'), headers: {'Authorization': 'Bearer $token'});
      if (res.statusCode == 200) setState(() { _meds = jsonDecode(res.body); });
    } catch (_) {} finally { setState(() { _loadingMeds = false; }); }
  }

  Future<void> _deleteLab(String id) async {
    final token = await _getToken();
    try { await http.delete(Uri.parse('$baseUrl/advanced/labs/$id'), headers: {'Authorization': 'Bearer $token'}); _loadLabs(); } catch (_) {}
  }

  Future<void> _deleteMed(String id) async {
    final token = await _getToken();
    try { await http.delete(Uri.parse('$baseUrl/advanced/medications/$id'), headers: {'Authorization': 'Bearer $token'}); _loadMeds(); } catch (_) {}
  }

  void _showAddLabDialog() {
    final testTypeCtrl = TextEditingController();
    final valueCtrl = TextEditingController();
    final unitCtrl = TextEditingController();
    final refCtrl = TextEditingController();
    final dateCtrl = TextEditingController(text: DateTime.now().toIso8601String().split('T')[0]);
    showDialog(context: context, builder: (ctx) => AlertDialog(
      title: const Text('Add Lab Result'),
      content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
        TextField(controller: testTypeCtrl, decoration: const InputDecoration(labelText: 'Test Type (e.g. Ferritin)')),
        TextField(controller: valueCtrl, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Value')),
        TextField(controller: unitCtrl, decoration: const InputDecoration(labelText: 'Unit (e.g. ng/mL)')),
        TextField(controller: refCtrl, decoration: const InputDecoration(labelText: 'Reference Range (optional)')),
        TextField(controller: dateCtrl, decoration: const InputDecoration(labelText: 'Test Date (YYYY-MM-DD)')),
      ])),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
        ElevatedButton(
          style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white),
          onPressed: () async {
            // Capture values BEFORE any async gap so controllers aren't disposed
            final testType = testTypeCtrl.text.trim();
            final value = double.tryParse(valueCtrl.text.trim()) ?? 0;
            final unit = unitCtrl.text.trim();
            final ref = refCtrl.text.trim();
            final date = dateCtrl.text.trim();
            if (testType.isEmpty || unit.isEmpty || date.isEmpty) return;
            final token = await _getToken();
            try {
              final res = await http.post(
                Uri.parse('$baseUrl/advanced/labs'),
                headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $token'},
                body: jsonEncode({'test_type': testType, 'value': value, 'unit': unit, 'reference_range': ref.isEmpty ? null : ref, 'test_date': date}),
              );
              if (res.statusCode == 201) {
                if (ctx.mounted) Navigator.pop(ctx);
                if (mounted) {
                  await _loadLabs();
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Lab result saved ✓'), backgroundColor: Color(0xFF5C8A6E)),
                  );
                }
              } else {
                if (ctx.mounted) {
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Save failed: ${res.statusCode}'), backgroundColor: const Color(0xFFB0524A)),
                  );
                }
              }
            } catch (e) {
              if (ctx.mounted) {
                ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('Error: $e'), backgroundColor: const Color(0xFFB0524A)),
                );
              }
            }
          },
          child: const Text('Save'),
        ),
      ],
    ));
  }

  void _showAddMedDialog() {
    final nameCtrl = TextEditingController();
    final dosageCtrl = TextEditingController();
    final freqCtrl = TextEditingController();
    final startCtrl = TextEditingController(text: DateTime.now().toIso8601String().split('T')[0]);
    final notesCtrl = TextEditingController();
    showDialog(context: context, builder: (ctx) => AlertDialog(
      title: const Text('Add Medication'),
      content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, children: [
        TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'Medication Name')),
        TextField(controller: dosageCtrl, decoration: const InputDecoration(labelText: 'Dosage (e.g. 200mg)')),
        TextField(controller: freqCtrl, decoration: const InputDecoration(labelText: 'Frequency (e.g. Once daily)')),
        TextField(controller: startCtrl, decoration: const InputDecoration(labelText: 'Start Date (YYYY-MM-DD)')),
        TextField(controller: notesCtrl, decoration: const InputDecoration(labelText: 'Notes (optional)')),
      ])),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
        ElevatedButton(
          style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white),
          onPressed: () async {
            // Capture values BEFORE any async gap so controllers aren't disposed
            final name = nameCtrl.text.trim();
            final dosage = dosageCtrl.text.trim();
            final freq = freqCtrl.text.trim();
            final start = startCtrl.text.trim();
            final notes = notesCtrl.text.trim();
            if (name.isEmpty || start.isEmpty) return;
            final token = await _getToken();
            try {
              final res = await http.post(
                Uri.parse('$baseUrl/advanced/medications'),
                headers: {'Content-Type': 'application/json', 'Authorization': 'Bearer $token'},
                body: jsonEncode({'name': name, 'dosage': dosage.isEmpty ? null : dosage, 'frequency': freq.isEmpty ? null : freq, 'start_date': start, 'notes': notes.isEmpty ? null : notes}),
              );
              if (res.statusCode == 201) {
                if (ctx.mounted) Navigator.pop(ctx);
                if (mounted) {
                  await _loadMeds();
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('Medication saved ✓'), backgroundColor: Color(0xFF5C8A6E)),
                  );
                }
              } else {
                if (ctx.mounted) {
                  ScaffoldMessenger.of(ctx).showSnackBar(
                    SnackBar(content: Text('Save failed: ${res.statusCode}'), backgroundColor: const Color(0xFFB0524A)),
                  );
                }
              }
            } catch (e) {
              if (ctx.mounted) {
                ScaffoldMessenger.of(ctx).showSnackBar(
                  SnackBar(content: Text('Error: $e'), backgroundColor: const Color(0xFFB0524A)),
                );
              }
            }
          },
          child: const Text('Save'),
        ),
      ],
    ));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Health Data'),
        backgroundColor: Colors.white,
        foregroundColor: const Color(0xFF5B4A8A),
        bottom: TabBar(
          controller: _tabController,
          labelColor: const Color(0xFF5B4A8A),
          unselectedLabelColor: const Color(0xFF6E655D),
          indicatorColor: const Color(0xFF5B4A8A),
          tabs: const [
            Tab(icon: Icon(Icons.science_outlined), text: 'Lab Results'),
            Tab(icon: Icon(Icons.medication_outlined), text: 'Medications'),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: const Color(0xFF5B4A8A), foregroundColor: Colors.white,
        onPressed: () => _tabController.index == 0 ? _showAddLabDialog() : _showAddMedDialog(),
        child: const Icon(Icons.add),
      ),
      body: TabBarView(
        controller: _tabController,
        children: [
          _loadingLabs
              ? const Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A)))
              : _labs.isEmpty
                  ? const Center(child: Text('No lab results logged yet.', style: TextStyle(color: Color(0xFF6E655D))))
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _labs.length,
                      itemBuilder: (ctx, i) {
                        final lab = _labs[i];
                        return Card(
                          color: Colors.white, elevation: 0,
                          margin: const EdgeInsets.only(bottom: 10),
                          shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
                          child: ListTile(
                            title: Text(lab['test_type']?.toString().toUpperCase() ?? '', style: const TextStyle(fontWeight: FontWeight.w600)),
                            subtitle: Text('${lab['value']} ${lab['unit']}  ·  ${lab['test_date']}${lab['reference_range'] != null ? '\nRef: ${lab['reference_range']}' : ''}'),
                            isThreeLine: lab['reference_range'] != null,
                            trailing: IconButton(icon: const Icon(Icons.delete_outline, color: Color(0xFFB0524A)), onPressed: () => _deleteLab(lab['id'])),
                          ),
                        );
                      },
                    ),
          _loadingMeds
              ? const Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A)))
              : _meds.isEmpty
                  ? const Center(child: Text('No medications logged yet.', style: TextStyle(color: Color(0xFF6E655D))))
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _meds.length,
                      itemBuilder: (ctx, i) {
                        final med = _meds[i];
                        return Card(
                          color: Colors.white, elevation: 0,
                          margin: const EdgeInsets.only(bottom: 10),
                          shape: RoundedRectangleBorder(side: const BorderSide(color: Color(0xFFE7E0D9)), borderRadius: BorderRadius.circular(12)),
                          child: ListTile(
                            title: Text(med['name'] ?? '', style: const TextStyle(fontWeight: FontWeight.w600)),
                            subtitle: Text('${med['dosage'] ?? ''}  ·  ${med['frequency'] ?? ''}\nStarted: ${med['start_date'] ?? ''}'),
                            isThreeLine: true,
                            trailing: IconButton(icon: const Icon(Icons.delete_outline, color: Color(0xFFB0524A)), onPressed: () => _deleteMed(med['id'])),
                          ),
                        );
                      },
                    ),
        ],
      ),
    );
  }
}
