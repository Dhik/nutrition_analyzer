from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Q, Avg, Count
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import json

from .models import UserProfile, NutritionAnalysis, Recipe, ChatMessage, HealthLog
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, NutritionAnalysisSerializer,
    RecipeSerializer, ChatMessageSerializer, HealthLogSerializer, UserDashboardSerializer
)
from .ocr_service import extract_text_from_image
from .ai_service import analyze_food_for_diabetes, generate_diabetes_recipe, diabetes_chatbot_response

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'success': True,
                'message': 'Registrasi berhasil',
                'token': token.key,
                'user_id': user.id,
                'username': user.username
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({
                'success': False,
                'message': 'Username dan password diperlukan'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        
        if user:
            token, created = Token.objects.get_or_create(user=user)
            
            try:
                profile = UserProfile.objects.get(user=user)
                has_profile = True
            except UserProfile.DoesNotExist:
                has_profile = False
            
            return Response({
                'success': True,
                'message': 'Login berhasil',
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'has_profile': has_profile
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'message': 'Username atau password salah'
        }, status=status.HTTP_401_UNAUTHORIZED)

@method_decorator(csrf_exempt, name='dispatch')
class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response({
                'success': True,
                'data': serializer.data
            })
        except UserProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Profile belum dibuat'
            }, status=status.HTTP_404_NOT_FOUND)
    
    def post(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        except UserProfile.DoesNotExist:
            serializer = UserProfileSerializer(data=request.data)
        
        if serializer.is_valid():
            profile = serializer.save(user=request.user)
            return Response({
                'success': True,
                'message': 'Profile berhasil disimpan',
                'data': UserProfileSerializer(profile).data
            })
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

@method_decorator(csrf_exempt, name='dispatch')
class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        try:
            profile = UserProfile.objects.get(user=user)
        except UserProfile.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Profile belum dibuat'
            }, status=status.HTTP_404_NOT_FOUND)
        
        recent_analyses = NutritionAnalysis.objects.filter(user=user)[:5]
        recent_recipes = Recipe.objects.filter(user=user)[:3]
        health_stats = self.get_health_statistics(user)
        weekly_summary = self.get_weekly_summary(user)
        
        return Response({
            'success': True,
            'data': {
                'profile': UserProfileSerializer(profile).data,
                'recent_analyses': NutritionAnalysisSerializer(recent_analyses, many=True).data,
                'recent_recipes': RecipeSerializer(recent_recipes, many=True).data,
                'health_stats': health_stats,
                'weekly_summary': weekly_summary,
                'quick_tips': self.get_daily_tips(profile)
            }
        })
    
    def get_health_statistics(self, user):
        """Get user health statistics"""
        seven_days_ago = datetime.now() - timedelta(days=7)
        
        sugar_logs = HealthLog.objects.filter(
            user=user,
            log_type='gula_darah',
            tanggal_log__gte=seven_days_ago
        )
        
        avg_sugar = sugar_logs.aggregate(avg=Avg('nilai'))['avg']
        total_analyses = NutritionAnalysis.objects.filter(user=user).count()
        total_recipes = Recipe.objects.filter(user=user).count()
        diabetes_friendly_foods = NutritionAnalysis.objects.filter(
            user=user, 
            is_diabetes_friendly=True
        ).count()
        
        return {
            'rata_rata_gula_darah': round(avg_sugar, 1) if avg_sugar else None,
            'total_analisis_makanan': total_analyses,
            'total_resep': total_recipes,
            'makanan_aman_diabetes': diabetes_friendly_foods,
            'persentase_makanan_aman': round((diabetes_friendly_foods / max(total_analyses, 1)) * 100, 1)
        }
    
    def get_weekly_summary(self, user):
        """Get weekly activity summary"""
        seven_days_ago = datetime.now() - timedelta(days=7)
        
        analyses_this_week = NutritionAnalysis.objects.filter(
            user=user,
            created_at__gte=seven_days_ago
        ).count()
        
        recipes_this_week = Recipe.objects.filter(
            user=user,
            created_at__gte=seven_days_ago
        ).count()
        
        return {
            'analisis_minggu_ini': analyses_this_week,
            'resep_minggu_ini': recipes_this_week,
            'target_mingguan': 7,
            'pencapaian': f"{min(100, (analyses_this_week / 7) * 100):.0f}%"
        }
    
    def get_daily_tips(self, profile):
        """Get personalized daily tips"""
        tips = []
        
        if profile.kadar_gula_terakhir:
            if profile.kadar_gula_terakhir > 180:
                tips.append("Kadar gula darah Anda tinggi. Pertimbangkan untuk mengurangi karbohidrat hari ini.")
            elif profile.kadar_gula_terakhir < 80:
                tips.append("Kadar gula darah Anda rendah. Pastikan makan teratur dan bawa camilan darurat.")
        
        if profile.bmi and profile.bmi > 25:
            tips.append("BMI Anda di atas normal. Cobalah resep rendah kalori yang tersedia di aplikasi.")
        
        tips.extend([
            "Jangan lupa minum air putih minimal 8 gelas sehari",
            "Aktivitas fisik 30 menit sehari dapat membantu kontrol gula darah",
            "Periksa label makanan sebelum membeli menggunakan fitur scan kami"
        ])
        
        return tips[:3]  # Return max 3 tips

# ============ Nutrition Analysis Views ============
# @method_decorator(csrf_exempt, name='dispatch')
# class NutritionAnalysisView(APIView):
#     parser_classes = (MultiPartParser, FormParser)
#     permission_classes = [permissions.IsAuthenticated]
    
#     def post(self, request):
#         try:
#             if 'image' not in request.FILES:
#                 return Response({
#                     'success': False,
#                     'error': 'Gambar tidak ditemukan'
#                 }, status=status.HTTP_400_BAD_REQUEST)
            
#             # Get user profile for context
#             try:
#                 user_profile = UserProfile.objects.get(user=request.user)
#             except UserProfile.DoesNotExist:
#                 user_profile = None
            
#             # Create analysis record
#             analysis = NutritionAnalysis.objects.create(
#                 user=request.user,
#                 image=request.FILES['image']
#             )
            
#             # Extract text from image
#             extracted_text = extract_text_from_image(analysis.image.path)
#             analysis.extracted_text = extracted_text
            
#             if extracted_text and len(extracted_text.strip()) > 10:
#                 # Analyze with diabetes-focused AI
#                 diabetes_analysis = analyze_food_for_diabetes(extracted_text, user_profile)
#                 analysis.nutrition_analysis = diabetes_analysis
                
#                 # Generate diabetes-specific insights
#                 if 'diabetes_friendly' in diabetes_analysis:
#                     analysis.is_diabetes_friendly = diabetes_analysis.get('diabetes_friendly', False)
                
#                 # Generate insights text
#                 analysis.insights = self.generate_diabetes_insights(diabetes_analysis, user_profile)
                
#             else:
#                 analysis.insights = "Tidak dapat mengekstrak teks dari gambar. Pastikan gambar jelas dan mengandung informasi komposisi."
            
#             analysis.save()
            
#             return Response({
#                 'success': True,
#                 'data': NutritionAnalysisSerializer(analysis).data,
#                 'message': 'Analisis berhasil'
#             }, status=status.HTTP_201_CREATED)
            
#         except Exception as e:
#             return Response({
#                 'success': False,
#                 'error': f'Analisis gagal: {str(e)}'
#             }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
#     def get(self, request):
#         """Get user's nutrition analysis history"""
#         analyses = NutritionAnalysis.objects.filter(user=request.user)[:20]
#         return Response({
#             'success': True,
#             'data': NutritionAnalysisSerializer(analyses, many=True).data
#         })
    
#     def generate_diabetes_insights(self, analysis, user_profile):
#         """Generate diabetes-specific insights"""
#         insights = []
        
#         if 'nama_produk' in analysis:
#             insights.append(f"📦 **Produk**: {analysis['nama_produk']}")
        
#         if 'diabetes_friendly' in analysis:
#             status = "✅ AMAN" if analysis['diabetes_friendly'] else "⚠️ HATI-HATI"
#             insights.append(f"🩺 **Status Diabetes**: {status}")
        
#         if 'skor_diabetes' in analysis:
#             insights.append(f"⭐ **Skor Keamanan**: {analysis['skor_diabetes']}/10")
        
#         if 'indeks_glikemik_estimasi' in analysis:
#             insights.append(f"📊 **Indeks Glikemik**: {analysis['indeks_glikemik_estimasi']}")
        
#         if 'porsi_aman' in analysis:
#             insights.append(f"🍽️ **Porsi Aman**: {analysis['porsi_aman']}")
        
#         if 'dampak_gula_darah' in analysis:
#             insights.append(f"📈 **Dampak Gula Darah**: {analysis['dampak_gula_darah']}")
        
#         if 'tips_konsumsi' in analysis and analysis['tips_konsumsi']:
#             tips = '\n   • '.join(analysis['tips_konsumsi'])
#             insights.append(f"💡 **Tips Konsumsi**:\n   • {tips}")
        
#         if 'peringatan' in analysis and analysis['peringatan']:
#             warnings = '\n   • '.join(analysis['peringatan'])
#             insights.append(f"⚠️ **Peringatan**:\n   • {warnings}")
        
#         if 'alternatif_sehat' in analysis and analysis['alternatif_sehat']:
#             alternatives = '\n   • '.join(analysis['alternatif_sehat'])
#             insights.append(f"🔄 **Alternatif Sehat**:\n   • {alternatives}")
        
#         return "\n\n".join(insights) if insights else "Analisis selesai."

@method_decorator(csrf_exempt, name='dispatch')
class NutritionAnalysisView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        try:
            if 'image' not in request.FILES:
                return Response({
                    'success': False,
                    'error': 'Gambar tidak ditemukan'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if request.user.is_authenticated:
                user = request.user
            else:
                try:
                    user, created = User.objects.get_or_create(
                        username='anonymous',
                        defaults={
                            'email': 'anonymous@diabetcare.com',
                            'first_name': 'Anonymous',
                            'last_name': 'User'
                        }
                    )
                    if created:
                        print(f"Created anonymous user with ID: {user.id}")
                except Exception as e:
                    print(f"Error creating anonymous user: {e}")
                    return Response({
                        'success': False,
                        'error': f'Failed to create user: {str(e)}'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            if not user or not user.id:
                return Response({
                    'success': False,
                    'error': 'Invalid user'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            print(f"Using user ID: {user.id}")
            
            analysis = NutritionAnalysis.objects.create(
                user=user,
                image=request.FILES['image']
            )
            
            extracted_text = extract_text_from_image(analysis.image.path)
            analysis.extracted_text = extracted_text
            
            if extracted_text and len(extracted_text.strip()) > 10:
                user_profile = None
                if hasattr(user, 'userprofile'):
                    user_profile = user.userprofile
                
                diabetes_analysis = analyze_food_for_diabetes(extracted_text, user_profile)
                analysis.nutrition_analysis = diabetes_analysis
                
                if 'diabetes_friendly' in diabetes_analysis:
                    analysis.is_diabetes_friendly = diabetes_analysis.get('diabetes_friendly', False)
                
                analysis.insights = self.generate_diabetes_insights(diabetes_analysis)
            else:
                analysis.insights = "Tidak dapat mengekstrak teks dari gambar. Pastikan gambar jelas dan mengandung informasi komposisi."
            
            analysis.save()
            
            return Response({
                'success': True,
                'data': NutritionAnalysisSerializer(analysis).data,
                'message': 'Analisis berhasil'
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"Analysis error: {e}")
            return Response({
                'success': False,
                'error': f'Analisis gagal: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get(self, request):
        """Get analysis history - only for authenticated users"""
        if not request.user.is_authenticated:
            return Response({
                'success': True,
                'data': [],
                'message': 'Login untuk melihat riwayat'
            })
        
        analyses = NutritionAnalysis.objects.filter(user=request.user)[:20]
        return Response({
            'success': True,
            'data': NutritionAnalysisSerializer(analyses, many=True).data
        })
    
    def generate_diabetes_insights(self, analysis):
        """Generate diabetes-specific insights"""
        insights = []
        
        if 'nama_produk' in analysis:
            insights.append(f"📦 **Produk**: {analysis['nama_produk']}")
        
        if 'diabetes_friendly' in analysis:
            status_text = "✅ AMAN" if analysis['diabetes_friendly'] else "⚠️ HATI-HATI"
            insights.append(f"🩺 **Status Diabetes**: {status_text}")
        
        if 'skor_diabetes' in analysis:
            insights.append(f"⭐ **Skor Keamanan**: {analysis['skor_diabetes']}/10")
        
        if 'rekomendasi_konsumsi' in analysis:
            insights.append(f"🍽️ **Rekomendasi**: {analysis['rekomendasi_konsumsi']}")
        
        if 'dampak_gula_darah' in analysis:
            insights.append(f"📈 **Dampak Gula Darah**: {analysis['dampak_gula_darah']}")
        
        return "\n\n".join(insights) if insights else "Analisis selesai."

@method_decorator(csrf_exempt, name='dispatch')
class RecipeGeneratorView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            budget = request.data.get('budget', 50000)
            available_ingredients = request.data.get('available_ingredients', [])
            dietary_preferences = request.data.get('dietary_preferences', '')
            
            try:
                user_profile = UserProfile.objects.get(user=request.user)
            except UserProfile.DoesNotExist:
                user_profile = None
            
            recipe_data = generate_diabetes_recipe(
                budget, available_ingredients, dietary_preferences, user_profile
            )
            
            if 'error' not in recipe_data:
                recipe = Recipe.objects.create(
                    user=request.user,
                    nama_resep=recipe_data.get('nama_resep', 'Resep Diabetes'),
                    deskripsi=recipe_data.get('deskripsi', ''),
                    bahan_bahan=recipe_data.get('bahan_bahan', []),
                    langkah_langkah=recipe_data.get('langkah_langkah', []),
                    budget_estimasi=recipe_data.get('estimasi_budget', budget),
                    kalori_per_porsi=recipe_data.get('informasi_gizi', {}).get('kalori_per_porsi'),
                    indeks_glikemik=recipe_data.get('indeks_glikemik', 'Rendah'),
                    waktu_memasak=recipe_data.get('waktu_memasak'),
                    porsi=recipe_data.get('porsi', 1),
                    is_diabetes_friendly=True
                )
                
                return Response({
                    'success': True,
                    'data': RecipeSerializer(recipe).data,
                    'ai_data': recipe_data,
                    'message': 'Resep berhasil dibuat'
                })
            else:
                return Response({
                    'success': False,
                    'error': recipe_data['error']
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Pembuatan resep gagal: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@method_decorator(csrf_exempt, name='dispatch')
class RecipeListView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get user's saved recipes"""
        recipes = Recipe.objects.filter(user=request.user)
        return Response({
            'success': True,
            'data': RecipeSerializer(recipes, many=True).data
        })
    
    def delete(self, request, recipe_id):
        """Delete a recipe"""
        try:
            recipe = Recipe.objects.get(id=recipe_id, user=request.user)
            recipe.delete()
            return Response({
                'success': True,
                'message': 'Resep berhasil dihapus'
            })
        except Recipe.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Resep tidak ditemukan'
            }, status=status.HTTP_404_NOT_FOUND)

@method_decorator(csrf_exempt, name='dispatch')
class ChatbotView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            user_message = request.data.get('message', '').strip()
            
            if not user_message:
                return Response({
                    'success': False,
                    'error': 'Pesan tidak boleh kosong'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                user_profile = UserProfile.objects.get(user=request.user)
            except UserProfile.DoesNotExist:
                user_profile = None
            
            recent_messages = ChatMessage.objects.filter(user=request.user)[:10]
            conversation_history = [
                {
                    'role': 'assistant' if msg.message_type == 'bot' else 'user',
                    'content': msg.content
                }
                for msg in reversed(recent_messages)
            ]
            
            ChatMessage.objects.create(
                user=request.user,
                message_type='user',
                content=user_message
            )
            
            bot_response = diabetes_chatbot_response(
                user_message, user_profile, conversation_history
            )
            
            ChatMessage.objects.create(
                user=request.user,
                message_type='bot',
                content=bot_response,
                context={
                    'user_profile_id': user_profile.id if user_profile else None,
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            return Response({
                'success': True,
                'data': {
                    'response': bot_response,
                    'timestamp': datetime.now().isoformat()
                }
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Chatbot error: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get(self, request):
        """Get chat history"""
        messages = ChatMessage.objects.filter(user=request.user)[:50]
        return Response({
            'success': True,
            'data': ChatMessageSerializer(messages, many=True).data
        })

@method_decorator(csrf_exempt, name='dispatch')
class HealthLogView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """Add health log entry"""
        try:
            log_data = request.data.copy()
            log_data['tanggal_log'] = datetime.now()
            
            serializer = HealthLogSerializer(data=log_data)
            if serializer.is_valid():
                health_log = serializer.save(user=request.user)
                
                if health_log.log_type == 'gula_darah':
                    try:
                        profile = UserProfile.objects.get(user=request.user)
                        profile.kadar_gula_terakhir = health_log.nilai
                        profile.save()
                    except UserProfile.DoesNotExist:
                        pass
                
                return Response({
                    'success': True,
                    'data': HealthLogSerializer(health_log).data,
                    'message': 'Log kesehatan berhasil disimpan'
                })
            
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                'success': False,
                'error': f'Gagal menyimpan log: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get(self, request):
        """Get health log history"""
        log_type = request.GET.get('type', None)
        days = int(request.GET.get('days', 30))
        
        logs = HealthLog.objects.filter(user=request.user)
        
        if log_type:
            logs = logs.filter(log_type=log_type)
        
        start_date = datetime.now() - timedelta(days=days)
        logs = logs.filter(tanggal_log__gte=start_date)
        
        return Response({
            'success': True,
            'data': HealthLogSerializer(logs, many=True).data
        })

@method_decorator(csrf_exempt, name='dispatch')
class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'message': 'DiabetCare API berjalan dengan baik',
            'version': '1.0.0',
            'features': [
                'Analisis makanan untuk diabetes',
                'Generator resep sehat',
                'Chatbot dokter diabetes',
                'Tracking kesehatan'
            ]
        })

@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            # Delete the user's token
            token = Token.objects.get(user=request.user)
            token.delete()
            
            return Response({
                'success': True,
                'message': 'Logout berhasil'
            })
        except Token.DoesNotExist:
            return Response({
                'success': True,
                'message': 'Sudah logout'
            })

@method_decorator(csrf_exempt, name='dispatch')
class StatisticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get comprehensive user statistics"""
        user = request.user
        
        today = datetime.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        total_scans = NutritionAnalysis.objects.filter(user=user).count()
        safe_foods = NutritionAnalysis.objects.filter(user=user, is_diabetes_friendly=True).count()
        scans_this_week = NutritionAnalysis.objects.filter(user=user, created_at__date__gte=week_ago).count()
        
        total_recipes = Recipe.objects.filter(user=user).count()
        recipes_this_week = Recipe.objects.filter(user=user, created_at__date__gte=week_ago).count()
        
        recent_sugar_logs = HealthLog.objects.filter(
            user=user, 
            log_type='gula_darah',
            tanggal_log__date__gte=week_ago
        ).order_by('tanggal_log')
        
        sugar_trend = "stabil"
        if len(recent_sugar_logs) >= 2:
            first_reading = recent_sugar_logs.first().nilai
            last_reading = recent_sugar_logs.last().nilai
            if last_reading > first_reading + 20:
                sugar_trend = "meningkat"
            elif last_reading < first_reading - 20:
                sugar_trend = "menurun"
        
        return Response({
            'success': True,
            'data': {
                'overview': {
                    'total_scan_makanan': total_scans,
                    'makanan_aman_diabetes': safe_foods,
                    'persentase_aman': round((safe_foods / max(total_scans, 1)) * 100, 1),
                    'total_resep': total_recipes,
                    'aktivitas_minggu_ini': {
                        'scan_makanan': scans_this_week,
                        'resep_baru': recipes_this_week
                    }
                },
                'health_trends': {
                    'gula_darah_trend': sugar_trend,
                    'jumlah_pencatatan_minggu_ini': recent_sugar_logs.count(),
                    'rata_rata_gula_darah': round(recent_sugar_logs.aggregate(avg=Avg('nilai'))['avg'] or 0, 1)
                },
                'recommendations': self.get_personalized_recommendations(user)
            }
        })
    
    def get_personalized_recommendations(self, user):
        """Get personalized recommendations based on user data"""
        recommendations = []
        
        try:
            profile = UserProfile.objects.get(user=user)
            
            if profile.bmi:
                if profile.bmi > 25:
                    recommendations.append({
                        'type': 'weight',
                        'title': 'Manajemen Berat Badan',
                        'message': 'BMI Anda di atas normal. Coba resep rendah kalori di aplikasi.',
                        'action': 'generate_recipe'
                    })
                elif profile.bmi < 18.5:
                    recommendations.append({
                        'type': 'weight',
                        'title': 'Penambahan Berat Badan',
                        'message': 'BMI Anda di bawah normal. Konsultasi dengan dokter untuk diet sehat.',
                        'action': 'chat_doctor'
                    })
            
            if profile.kadar_gula_terakhir:
                if profile.kadar_gula_terakhir > 180:
                    recommendations.append({
                        'type': 'blood_sugar',
                        'title': 'Gula Darah Tinggi',
                        'message': 'Kadar gula darah terakhir tinggi. Perbanyak scan makanan sebelum makan.',
                        'action': 'scan_food'
                    })
                elif profile.kadar_gula_terakhir < 80:
                    recommendations.append({
                        'type': 'blood_sugar',
                        'title': 'Gula Darah Rendah',
                        'message': 'Kadar gula darah rendah. Pastikan makan teratur dan bawa camilan darurat.',
                        'action': 'chat_doctor'
                    })
            
        except UserProfile.DoesNotExist:
            recommendations.append({
                'type': 'profile',
                'title': 'Lengkapi Profile',
                'message': 'Lengkapi data diri untuk mendapat rekomendasi yang lebih personal.',
                'action': 'complete_profile'
            })
        
        recommendations.extend([
            {
                'type': 'general',
                'title': 'Aktivitas Harian',
                'message': 'Jalan kaki 30 menit setiap hari dapat membantu kontrol gula darah.',
                'action': 'log_activity'
            },
            {
                'type': 'general',
                'title': 'Hidrasi',
                'message': 'Minum air putih minimal 8 gelas per hari.',
                'action': 'log_water'
            }
        ])
        
        return recommendations[:5]

# class NutritionAnalysisView(APIView):
#     parser_classes = (MultiPartParser, FormParser)
    
#     def post(self, request):
#         """
#         Process uploaded image and return nutrition analysis
#         """
#         try:
#             # Check if image was uploaded
#             if 'image' not in request.FILES:
#                 return Response(
#                     {'error': 'No image provided'}, 
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
            
#             # Create analysis record
#             analysis = NutritionAnalysis.objects.create(
#                 image=request.FILES['image']
#             )
            
#             # Extract text from image using OCR
#             image_path = analysis.image.path
#             extracted_text = extract_text_from_image(image_path)
#             analysis.extracted_text = extracted_text
            
#             # Analyze with AI if text was extracted
#             if extracted_text and len(extracted_text.strip()) > 10:
#                 ai_result = analyze_nutrition_with_ai(extracted_text)
#                 analysis.nutrition_analysis = ai_result['analysis']
#                 analysis.insights = ai_result['insights']
#             else:
#                 analysis.insights = "Could not extract readable text from the image. Please ensure the image is clear and contains nutrition information."
            
#             analysis.save()
            
#             # Return serialized data
#             serializer = NutritionAnalysisSerializer(analysis)
#             return Response({
#                 'success': True,
#                 'data': serializer.data,
#                 'message': 'Image processed successfully'
#             }, status=status.HTTP_201_CREATED)
            
#         except Exception as e:
#             return Response(
#                 {'error': f'Processing failed: {str(e)}'}, 
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )
    
#     def get(self, request):
#         """
#         Get list of previous analyses
#         """
#         analyses = NutritionAnalysis.objects.all()[:10]  # Last 10 analyses
#         serializer = NutritionAnalysisSerializer(analyses, many=True)
#         return Response({
#             'success': True,
#             'data': serializer.data
#         })

# class HealthCheckView(APIView):
    """
    Simple health check endpoint
    """
    def get(self, request):
        return Response({
            'status': 'healthy',
            'message': 'Nutrition Analyzer API is running'
        })