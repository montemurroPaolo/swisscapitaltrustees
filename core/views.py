from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt
from .models import SiteSettings, CoreValue, Service, TrustBenefit, ChatSession, ChatMessage
import json
import os
import openai

def get_site_context():
    """Get common site context"""
    settings = SiteSettings.objects.first()
    if not settings:
        settings = SiteSettings()
    return {
        'site': settings,
        'core_values': CoreValue.objects.all(),
        'services': Service.objects.all(),
        'trust_benefits': TrustBenefit.objects.all(),
    }

def get_ai_context_string():
    """Generate a text representation of the site content for the AI"""
    context_data = get_site_context()
    settings = context_data['site']
    
    context_str = f"""Company: {settings.site_name}
Tagline: {settings.tagline}
Contact: Phone {settings.phone}, Email {settings.email}
Address: {settings.address}
Location: Lausanne, Switzerland

ABOUT US:
Swiss Capital Guard Trustee was founded to provide high-level fiduciary services and asset protection solutions based on the Swiss tradition of precision and discretion. We operate under FINMA supervision, offering security and transparency in the international landscape.

CORE VALUES:
- Discretion: Absolute confidentiality and data protection in every operation.
- Expertise: A team of highly qualified professionals with international legal, fiscal and financial backgrounds.
- Protection: Tailored solutions to preserve and grow wealth, even in complex scenarios.
- Swiss Standards: Supervised by FINMA, operating according to highest principles of Swiss integrity and transparency.

SERVICES:
- Creation and Management of Trusts, Foundations and Customized Structures
- Estate and Wealth Planning for generational continuity and asset protection
- Strategic Support for Families and Businesses (corporate governance, restructuring)
- Solutions for Vulnerable Individuals (financial security structures)
- Solutions for Philanthropic Projects (charitable foundations)
- Management of Luxury Assets (artwork, yachts, jewelry, real estate)

WHY SET UP A TRUST:
1. Asset Protection: Assets segregated from personal estate, protected from creditors.
2. Efficient Succession Planning: Orderly generational wealth transfer, minimizing conflicts.
3. Flexibility and Adaptability: Tailored to specific needs across jurisdictions.
4. Confidentiality: High level of discretion for assets and beneficiaries.
5. Tax Efficiency: Optimized tax burden when properly structured.
"""
    return context_str

def home(request):
    context = get_site_context()
    return render(request, 'core/home.html', context)

def services(request):
    context = get_site_context()
    return render(request, 'core/services.html', context)

def about(request):
    context = get_site_context()
    return render(request, 'core/about.html', context)

def why_choose_us(request):
    context = get_site_context()
    return render(request, 'core/why_choose_us.html', context)

def trust_essentials(request):
    context = get_site_context()
    return render(request, 'core/trust_essentials.html', context)

def contact(request):
    context = get_site_context()
    return render(request, 'core/contact.html', context)

def cookies(request):
    context = get_site_context()
    return render(request, 'core/cookies.html', context)

def legal(request):
    context = get_site_context()
    return render(request, 'core/legal.html', context)

def privacy(request):
    context = get_site_context()
    return render(request, 'core/privacy.html', context)

@csrf_exempt
@require_POST
def chat_api(request):
    """API endpoint for the chat widget"""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')
        session_id = data.get('session_id')
        
        if not user_message:
            return JsonResponse({'error': 'No message provided'}, status=400)
        
        # Get or create session
        chat_session = None
        if session_id:
            try:
                chat_session = ChatSession.objects.get(session_id=session_id)
            except ChatSession.DoesNotExist:
                pass
        
        if not chat_session:
            chat_session = ChatSession.objects.create()
            
        # Save user message
        ChatMessage.objects.create(
            session=chat_session,
            role='user',
            content=user_message
        )
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            reply = "I apologize, but the chat service is currently being configured. Please contact us directly at info@swiss-trustees.com or call +41 216411280."
            ChatMessage.objects.create(session=chat_session, role='assistant', content=reply)
            return JsonResponse({'reply': reply, 'session_id': str(chat_session.session_id)})
        
        # Get site settings
        site_settings = SiteSettings.objects.first()
        site_name = site_settings.site_name if site_settings else "Swiss Capital Guard & Trustees SA"
        site_email = site_settings.email if site_settings else "info@swiss-trustees.com"
        
        # Build system prompt
        system_prompt = f"""You are the professional AI assistant for {site_name}.

CONTEXT FROM WEBSITE:
{get_ai_context_string()}

INSTRUCTIONS:
1. Answer ONLY based on the context provided above.
2. Tone: Professional, discreet, precise, Swiss-standard service.
3. Be CONCISE and SYNTHETIC. Maximum 2-3 sentences when possible.
4. Language: Detect the language of the user's message and reply in the SAME language.
5. If the answer is not in the context, politely suggest contacting the team at {site_email} or +41 216411280.
6. Do not make up information."""

        # Build messages with history
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add recent conversation history (last 10 messages)
        recent_messages = list(chat_session.messages.order_by('created_at'))[-10:]
        for msg in recent_messages:
            role = "assistant" if msg.role == 'assistant' else "user"
            messages.append({"role": role, "content": msg.content})
        
        # Call OpenAI
        client = openai.OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=250,
            temperature=0.4,
        )
        
        ai_reply = response.choices[0].message.content
        
        # Save AI response
        ChatMessage.objects.create(
            session=chat_session,
            role='assistant',
            content=ai_reply
        )
        
        return JsonResponse({
            'reply': ai_reply, 
            'session_id': str(chat_session.session_id)
        })
        
    except Exception as e:
        print(f"Chat API Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'error': str(e)}, status=500)

@require_GET
def chat_history(request):
    """Get chat history for a session"""
    session_id = request.GET.get('session_id')
    if not session_id:
        return JsonResponse({'messages': []})
        
    try:
        chat_session = ChatSession.objects.get(session_id=session_id)
        messages = chat_session.messages.all().order_by('created_at')
        return JsonResponse({
            'messages': [
                {'role': 'bot' if msg.role == 'assistant' else 'user', 'content': msg.content}
                for msg in messages
            ]
        })
    except ChatSession.DoesNotExist:
        return JsonResponse({'messages': []})
