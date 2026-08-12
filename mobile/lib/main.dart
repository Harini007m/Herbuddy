import 'dart:convert';
import 'dart:math';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

const String baseUrl = 'http://192.168.31.33:8000';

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
      return const Scaffold(
        body: Center(
          child: CircularProgressIndicator(color: Color(0xFF5B4A8A)),
        ),
      );
    }

    if (_token == null) {
      return const AuthScreen();
    }

    return const MainNavigationShell();
  }
}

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
    setState(() {
      _error = '';
      _loading = true;
    });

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
            Navigator.of(context).pushReplacement(
              MaterialPageRoute(builder: (_) => const MainNavigationShell()),
            );
          }
        } else {
          final err = jsonDecode(response.body);
          setState(() {
            _error = err['detail'] ?? 'Login failed';
          });
        }
      } else {
        // Register
        final regRes = await http.post(
          Uri.parse('$baseUrl/auth/register'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'email': email, 'password': password}),
        );

        if (regRes.statusCode == 201) {
          // Log in automatically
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
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(builder: (_) => const OnboardingScreen()),
              );
            }
          }
        } else {
          final err = jsonDecode(regRes.body);
          setState(() {
            _error = err['detail'] ?? 'Registration failed';
          });
        }
      }
    } catch (e) {
      setState(() {
        _error = 'Connection failed. Is the backend running at $baseUrl?';
      });
    } finally {
      setState(() {
        _loading = false;
      });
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
              const Text(
                'HERBUDDY',
                style: TextStyle(
                  fontFamily: 'Fraunces',
                  fontSize: 36,
                  fontWeight: FontWeight.w500,
                  color: Color(0xFF5B4A8A),
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'AI-Powered Women\'s Health Companion',
                textAlign: TextAlign.center,
                style: TextStyle(color: Color(0xFF6E655D)),
              ),
              const SizedBox(height: 40),
              Card(
                color: Colors.white,
                elevation: 0,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(16),
                  side: const BorderSide(color: Color(0xFFE7E0D9)),
                ),
                child: Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Column(
                    children: [
                      Text(
                        _isLogin ? 'Welcome Back' : 'Create Account',
                        style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w600),
                      ),
                      const SizedBox(height: 20),
                      TextField(
                        controller: _emailController,
                        decoration: const InputDecoration(
                          labelText: 'Email Address',
                          border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                        ),
                      ),
                      const SizedBox(height: 16),
                      TextField(
                        controller: _passwordController,
                        obscureText: true,
                        decoration: const InputDecoration(
                          labelText: 'Password',
                          border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                        ),
                      ),
                      if (_error.isNotEmpty) ...[
                        const SizedBox(height: 12),
                        Text(
                          _error,
                          style: const TextStyle(color: Color(0xFFB0524A), fontSize: 13),
                        ),
                      ],
                      const SizedBox(height: 20),
                      ElevatedButton(
                        onPressed: _loading ? null : _submit,
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xFF5B4A8A),
                          foregroundColor: Colors.white,
                          minimumSize: const Size.fromHeight(50),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        ),
                        child: _loading
                            ? const SizedBox(
                                height: 20,
                                width: 20,
                                child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                              )
                            : Text(_isLogin ? 'Sign In' : 'Sign Up'),
                      ),
                      const SizedBox(height: 16),
                      TextButton(
                        onPressed: () {
                          setState(() {
                            _isLogin = !_isLogin;
                            _error = '';
                          });
                        },
                        child: Text(
                          _isLogin ? 'Don\'t have an account? Sign Up' : 'Already have an account? Sign In',
                          style: const TextStyle(color: Color(0xFF5B4A8A)),
                        ),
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
    setState(() {
      _saving = true;
    });

    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final response = await http.put(
        Uri.parse('$baseUrl/auth/profile'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
        body: jsonEncode({
          'age': int.tryParse(_ageController.text),
          'average_cycle_length': int.tryParse(_cycleController.text),
          'average_period_length': int.tryParse(_periodController.text),
          'known_conditions': [],
          'health_goals': []
        }),
      );

      if (response.statusCode == 200 && mounted) {
        Navigator.of(context).pushReplacement(
          MaterialPageRoute(builder: (_) => const MainNavigationShell()),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Failed to save profile')),
      );
    } finally {
      setState(() {
        _saving = false;
      });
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
            const Text(
              'Customize your cycle parameters to help us configure predictions and insights.',
              style: TextStyle(color: Color(0xFF6E655D)),
            ),
            const SizedBox(height: 24),
            TextField(
              controller: _ageController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(
                labelText: 'Your Age (optional)',
                border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
              ),
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _cycleController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(
                labelText: 'Average Cycle Length (days)',
                border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
              ),
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _periodController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(
                labelText: 'Average Period Length (days)',
                border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
              ),
            ),
            const SizedBox(height: 32),
            ElevatedButton(
              onPressed: _saving ? null : _save,
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF5B4A8A),
                foregroundColor: Colors.white,
                minimumSize: const Size.fromHeight(50),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
              child: const Text('Complete Setup'),
            ),
          ],
        ),
      ),
    );
  }
}

// --- SIGNATURE PHASE ARC PAINTER ---
class PhaseArcPainter extends CustomPainter {
  final double progress;
  final Color activeColor;

  PhaseArcPainter({required this.progress, required this.activeColor});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = min(size.width / 2, size.height / 2) - 8;

    final paintBg = Paint()
      ..color = const Color(0xFFE7E0D9)
      ..strokeWidth = 6
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    final paintActive = Paint()
      ..color = activeColor
      ..strokeWidth = 8
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    // Renders a 240-degree arc with a gap at the bottom
    // Start angle is 150 degrees (in radians)
    const startAngle = 150 * pi / 180;
    const sweepAngle = 240 * pi / 180;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      startAngle,
      sweepAngle,
      false,
      paintBg,
    );

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      startAngle,
      sweepAngle * progress,
      false,
      paintActive,
    );
  }

  @override
  bool shouldRepaint(covariant PhaseArcPainter oldDelegate) {
    return oldDelegate.progress != progress || oldDelegate.activeColor != activeColor;
  }
}

// --- APP SHELL & NAVIGATION ---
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
        onTap: (index) {
          setState(() {
            _currentIndex = index;
          });
        },
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.home), label: 'Home'),
          BottomNavigationBarItem(icon: Icon(Icons.calendar_month), label: 'Track'),
          BottomNavigationBarItem(icon: Icon(Icons.chat_bubble), label: 'Assistant'),
          BottomNavigationBarItem(icon: Icon(Icons.bar_chart), label: 'Insights'),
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
  void initState() {
    super.initState();
    _loadPrediction();
  }

  Future<void> _loadPrediction() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/cycles/prediction'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (res.statusCode == 200) {
        setState(() {
          _prediction = jsonDecode(res.body);
        });
      }
    } catch (e) {
      // Offline fallback
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  Color _getPhaseColor(String phase) {
    switch (phase.toLowerCase()) {
      case 'menstrual':
        return const Color(0xFFB0524A);
      case 'follicular':
        return const Color(0xFFA8A15C);
      case 'ovulatory':
        return const Color(0xFF4F8A7B);
      case 'luteal':
        return const Color(0xFF7A6A9E);
      default:
        return const Color(0xFFE7E0D9);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Center(child: CircularProgressIndicator(color: Color(0xFF5B4A8A)));
    }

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
          const Text(
            'HERBUDDY',
            style: TextStyle(fontFamily: 'Fraunces', fontSize: 28, color: Color(0xFF5B4A8A), fontWeight: FontWeight.w500),
          ),
          const SizedBox(height: 20),
          Card(
            color: Colors.white,
            elevation: 0,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(16),
              side: const BorderSide(color: Color(0xFFE7E0D9)),
            ),
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 24.0, horizontal: 16),
              child: Center(
                child: hasPrediction
                    ? Column(
                        children: [
                          CustomPaint(
                            size: const Size(180, 180),
                            painter: PhaseArcPainter(
                              progress: day / avgLen,
                              activeColor: _getPhaseColor(phase),
                            ),
                            child: SizedBox(
                              height: 180,
                              width: 180,
                              child: Column(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  const Text('CYCLE DAY', style: TextStyle(color: Color(0xFF6E655D), fontSize: 11)),
                                  Text(
                                    '$day',
                                    style: const TextStyle(
                                      fontFamily: 'IBM Plex Mono',
                                      fontSize: 38,
                                      fontWeight: FontWeight.w500,
                                    ),
                                  ),
                                  Container(
                                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                                    decoration: BoxDecoration(
                                      color: _getPhaseColor(phase).withOpacity(0.12),
                                      borderRadius: BorderRadius.circular(12),
                                    ),
                                    child: Text(
                                      phase.toUpperCase(),
                                      style: TextStyle(
                                        color: _getPhaseColor(phase),
                                        fontWeight: FontWeight.w600,
                                        fontSize: 12,
                                      ),
                                    ),
                                  )
                                ],
                              ),
                            ),
                          ),
                          const SizedBox(height: 16),
                          Text(
                            'Next period in $countdown days',
                            style: const TextStyle(fontWeight: FontWeight.w500, fontSize: 16),
                          )
                        ],
                      )
                    : const Padding(
                        padding: EdgeInsets.all(20.0),
                        child: Text(
                          'No cycles logged yet. Navigate to the Track screen to add your period dates.',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: Color(0xFF6E655D)),
                        ),
                      ),
              ),
            ),
          ),
          const SizedBox(height: 20),
          const Card(
            color: Colors.white,
            elevation: 0,
            margin: EdgeInsets.zero,
            shape: RoundedRectangleBorder(
              side: BorderSide(color: Color(0xFFE7E0D9)),
              borderRadius: BorderRadius.all(Radius.circular(16)),
            ),
            child: Padding(
              padding: EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Daily Wellness Suggestion', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15)),
                  SizedBox(height: 6),
                  Text(
                    'Ensure you stay hydrated and rest properly today. Consider tracking any signs of mood swings or cramps to help build early awareness predictions.',
                    style: TextStyle(color: Color(0xFF6E655D), fontSize: 13),
                  ),
                ],
              ),
            ),
          )
        ],
      ),
    );
  }
}

// --- SCREEN 2: TRACK LOGS ---
class TrackScreen extends StatefulWidget {
  const TrackScreen({super.key});

  @override
  State<TrackScreen> createState() => _TrackScreenState();
}

class _TrackScreenState extends State<TrackScreen> {
  List<dynamic> _cycles = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadCycles();
  }

  Future<void> _loadCycles() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/cycles'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (res.statusCode == 200) {
        setState(() {
          _cycles = jsonDecode(res.body);
        });
      }
    } catch (e) {
      // handle error
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  Future<void> _addCycle() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    final dateStr = DateTime.now().toIso8601String().split('T')[0];

    try {
      final res = await http.post(
        Uri.parse('$baseUrl/cycles'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
        body: jsonEncode({
          'start_date': dateStr,
          'end_date': null,
          'flow_intensity': 'medium',
          'notes': ''
        }),
      );

      if (res.statusCode == 201) {
        _loadCycles();
      }
    } catch (e) {
      // error
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }

    return Padding(
      padding: const EdgeInsets.all(20.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text(
                'Track Rhythms',
                style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500),
              ),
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
                        color: Colors.white,
                        elevation: 0,
                        shape: RoundedRectangleBorder(
                          side: const BorderSide(color: Color(0xFFE7E0D9)),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: ListTile(
                          title: Text('Start Date: ${item['start_date']}'),
                          subtitle: Text('Flow Intensity: ${item['flow_intensity'] ?? 'Medium'}'),
                          trailing: const Icon(Icons.circle, color: Color(0xFFB0524A)),
                        ),
                      );
                    },
                  ),
          )
        ],
      ),
    );
  }
}

// --- SCREEN 3: CHAT ASSISTANT ---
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
  void initState() {
    super.initState();
    _startChatSession();
    _loadMemory();
  }

  Future<void> _loadMemory() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/assistant/memory'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (res.statusCode == 200) {
        final data = jsonDecode(res.body);
        if (data['has_memory'] == true) {
          setState(() {
            _recalledMemory = data['recalled_memory'];
          });
        }
      }
    } catch (e) {
      // fail silently
    }
  }

  Future<void> _startChatSession() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/assistant/conversations'),
        headers: {'Authorization': 'Bearer $token'},
      );

      final List convs = jsonDecode(res.body);
      if (convs.isNotEmpty) {
        setState(() {
          _conversationId = convs[0]['id'];
        });
        _loadMessages(convs[0]['id']);
      } else {
        // Create new
        final createRes = await http.post(
          Uri.parse('$baseUrl/assistant/conversations'),
          headers: {'Authorization': 'Bearer $token'},
        );
        final newConv = jsonDecode(createRes.body);
        setState(() {
          _conversationId = newConv['id'];
        });
      }
    } catch (e) {
      // err
    }
  }

  Future<void> _loadMessages(String convId) async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/assistant/conversations/$convId/messages'),
        headers: {'Authorization': 'Bearer $token'},
      );

      final List msgs = jsonDecode(res.body);
      setState(() {
        _messages.clear();
        for (var m in msgs) {
          _messages.add({
            'role': m['role'],
            'content': m['content'],
          });
        }
      });
    } catch (e) {
      // error
    }
  }

  Future<void> _sendMessage() async {
    final text = _controller.text.trim();
    if (text.isEmpty || _conversationId == null) return;

    _controller.clear();
    setState(() {
      _messages.add({'role': 'user', 'content': text});
      _loading = true;
    });

    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.post(
        Uri.parse('$baseUrl/assistant/conversations/$_conversationId/messages'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
        body: jsonEncode({'content': text}),
      );

      if (res.statusCode == 200) {
        final data = jsonDecode(res.body);
        setState(() {
          _messages.add({
            'role': data['role'],
            'content': data['content'],
          });
        });
      }
    } catch (e) {
      // handle error
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Container(
          padding: const EdgeInsets.all(16),
          decoration: const BoxDecoration(
            border: Border(bottom: BorderSide(color: Color(0xFFE7E0D9))),
          ),
          child: const Row(
            children: [
              Icon(Icons.assistant, color: Color(0xFF5B4A8A)),
              SizedBox(width: 8),
              Text('Ask HERBUDDY', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 16)),
            ],
          ),
        ),
        if (_recalledMemory != null)
          AnimatedSize(
            duration: const Duration(milliseconds: 300),
            child: Container(
              margin: const EdgeInsets.all(12),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              decoration: BoxDecoration(
                color: const Color(0xFFF4F0EA),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: const Color(0xFFE7E0D9)),
              ),
              child: Row(
                children: [
                  const Icon(Icons.history, color: Color(0xFF5B4A8A), size: 20),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      _recalledMemory!,
                      style: const TextStyle(
                        fontSize: 13,
                        color: Color(0xFF5E554F),
                        fontStyle: FontStyle.italic,
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  GestureDetector(
                    onTap: () {
                      setState(() {
                        _recalledMemory = null;
                      });
                    },
                    child: const Icon(
                      Icons.close,
                      color: Color(0xFF8C8076),
                      size: 18,
                    ),
                  ),
                ],
              ),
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
                          color: isUser
                              ? const Color(0xFF5B4A8A)
                              : (isSystemRedflag ? const Color(0x18B0524A) : Colors.white),
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(
                            color: isSystemRedflag ? const Color(0xFFB0524A) : const Color(0xFFE7E0D9),
                          ),
                        ),
                        child: Text(
                          msg['content'] ?? '',
                          style: TextStyle(
                            color: isUser ? Colors.white : Colors.black87,
                            fontSize: 14,
                          ),
                        ),
                      ),
                    );
                  },
                ),
        ),
        if (_loading)
          const Padding(
            padding: EdgeInsets.all(8.0),
            child: LinearProgressIndicator(color: Color(0xFF5B4A8A)),
          ),
        Padding(
          padding: const EdgeInsets.all(12.0),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _controller,
                  decoration: const InputDecoration(
                    hintText: 'Type your message...',
                    border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              IconButton(
                onPressed: _sendMessage,
                icon: const Icon(Icons.send, color: Color(0xFF5B4A8A)),
              )
            ],
          ),
        )
      ],
    );
  }
}

// --- SCREEN 4: RISK ASSESSMENT ---
class InsightsScreen extends StatefulWidget {
  const InsightsScreen({super.key});

  @override
  State<InsightsScreen> createState() => _InsightsScreenState();
}

class _InsightsScreenState extends State<InsightsScreen> {
  List<dynamic> _risks = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadRisks();
  }

  Future<void> _loadRisks() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token');

    try {
      final res = await http.get(
        Uri.parse('$baseUrl/risk-assessment'),
        headers: {'Authorization': 'Bearer $token'},
      );

      if (res.statusCode == 200) {
        setState(() {
          _risks = jsonDecode(res.body);
        });
      }
    } catch (e) {
      // error
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  Color _getRiskColor(String band) {
    switch (band.toLowerCase()) {
      case 'low':
        return const Color(0xFF5C8A6E);
      case 'moderate':
        return const Color(0xFFB3893A);
      case 'elevated':
        return const Color(0xFFB0524A);
      default:
        return const Color(0xFF6E655D);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }

    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Health Insights',
            style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500),
          ),
          const SizedBox(height: 20),
          ..._risks.map((risk) {
            final title = risk['condition_type'].toString().replaceAll('_', ' ').toUpperCase();
            final band = risk['risk_band'].toString().toUpperCase();
            final color = _getRiskColor(risk['risk_band']);

            return Card(
              color: Colors.white,
              elevation: 0,
              margin: const EdgeInsets.only(bottom: 16),
              shape: RoundedRectangleBorder(
                side: const BorderSide(color: Color(0xFFE7E0D9)),
                borderRadius: BorderRadius.circular(16),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                          decoration: BoxDecoration(color: color.withOpacity(0.12), borderRadius: BorderRadius.circular(8)),
                          child: Text(
                            band,
                            style: TextStyle(color: color, fontWeight: FontWeight.w600, fontSize: 12),
                          ),
                        )
                      ],
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Analytical screening based on cycle logs. Frame these findings when consulting a clinician.',
                      style: TextStyle(color: Color(0xFF6E655D), fontSize: 13),
                    )
                  ],
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}

// --- SCREEN 5: PROFILE ---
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

    if (mounted) {
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const AuthScreen()),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('My Profile', style: TextStyle(fontFamily: 'Fraunces', fontSize: 24, fontWeight: FontWeight.w500)),
          const SizedBox(height: 30),
          Card(
            color: Colors.white,
            elevation: 0,
            shape: RoundedRectangleBorder(
              side: const BorderSide(color: Color(0xFFE7E0D9)),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Column(
              children: [
                ListTile(
                  leading: const Icon(Icons.privacy_tip_outlined),
                  title: const Text('Export My Data'),
                  onTap: () {
                    // JSON Export alert dialog
                    showDialog(
                      context: context,
                      builder: (context) => const AlertDialog(
                        title: Text('Data Export'),
                        content: Text('Your logs will sync to your device locally.'),
                      ),
                    );
                  },
                ),
                const Divider(height: 1, color: Color(0xFFE7E0D9)),
                ListTile(
                  leading: const Icon(Icons.logout),
                  title: const Text('Log Out'),
                  onTap: _logout,
                ),
              ],
            ),
          )
        ],
      ),
    );
  }
}
