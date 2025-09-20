from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login,logout
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
from django.contrib.staticfiles import finders
from django.contrib.auth.decorators import login_required
import requests
import subprocess
from django.http import HttpResponse
from django.http import JsonResponse
import os
from django.contrib.auth import logout
from django.contrib import messages  # import this at the top

def home_view(request):
	return render(request,'home.html')


def about_view(request):
	return render(request,'about.html')


def contact_view(request):
	return render(request,'contact.html')

@login_required(login_url="login")
def animation_view(request):
	if request.method == 'POST':
		text = request.POST.get('sen')
		url = "https://text-translator2.p.rapidapi.com/translate"
		headers = {
			"content-type": "application/x-www-form-urlencoded",
			"X-RapidAPI-Key": "0f491a5108mshbe7b62a9976bafbp15461ejsn7894515d0926",
			"X-RapidAPI-Host": "text-translator2.p.rapidapi.com",
		}
		data = {
			"source_language": "auto",
			"target_language": "en",
			"text": text,
		}
		response = requests.post(url, data=data, headers=headers)
		translation = response.json()
		text = translation["data"]["translatedText"]
		print("Translated text = ",text)
		#tokenizing the sentence
		text.lower()
		#tokenizing the sentence
		words = word_tokenize(text)

		tagged = nltk.pos_tag(words)
		tense = {}
		tense["future"] = len([word for word in tagged if word[1] == "MD"])
		tense["present"] = len([word for word in tagged if word[1] in ["VBP", "VBZ","VBG"]])
		tense["past"] = len([word for word in tagged if word[1] in ["VBD", "VBN"]])
		tense["present_continuous"] = len([word for word in tagged if word[1] in ["VBG"]])



		#stopwords that will be removed
		stop_words = set(["mightn't", 're', 'wasn', 'wouldn', 'be', 'has', 'that', 'does', 'shouldn', 'do', "you've",'off', 'for', "didn't", 'ain', 'haven', "weren't", 'are', "she's", "wasn't", 'its', "haven't", "wouldn't", 'don', 'weren', 's', "you'd", "don't", 'doesn', "hadn't", 'is', 'was', "that'll", "should've", 'a', 'then', 'the', 'mustn', 'nor', 'as', "it's", "needn't", 'd', 'am', 'have',  'hasn', 'o', "aren't", "you'll", "couldn't", "you're", "mustn't", 'didn', "doesn't", 'll', 'an', 'hadn', 'whom', 'y', "hasn't", 'itself', 'couldn', 'needn', "shan't", 'isn', 'been', 'such', 'shan', "shouldn't", 'aren', 'being', 'were', 'did', 'ma','t', 'having', 'mightn', 've', "isn't", "won't"])



		#removing stopwords and applying lemmatizing nlp process to words
		lr = WordNetLemmatizer()
		filtered_text = []
		for w,p in zip(words,tagged):
			if w not in stop_words:
				if p[1]=='VBG' or p[1]=='VBD' or p[1]=='VBZ' or p[1]=='VBN' or p[1]=='NN':
					filtered_text.append(lr.lemmatize(w,pos='v'))
				elif p[1]=='JJ' or p[1]=='JJR' or p[1]=='JJS'or p[1]=='RBR' or p[1]=='RBS':
					filtered_text.append(lr.lemmatize(w,pos='a'))

				else:
					filtered_text.append(lr.lemmatize(w))


		#adding the specific word to specify tense
		words = filtered_text
		temp=[]
		for w in words:
			if w=='I' or w=="i'm":
				temp.append('Me')
			else:
				temp.append(w)
		words = temp
		probable_tense = max(tense,key=tense.get)

		if probable_tense == "past" and tense["past"]>=1:
			temp = ["Before"]
			temp = temp + words
			words = temp
		elif probable_tense == "future" and tense["future"]>=1:
			if "Will" not in words:
					temp = ["Will"]
					temp = temp + words
					words = temp
			else:
				pass
		elif probable_tense == "present":
			if tense["present_continuous"]>=1:
				temp = ["Now"]
				temp = temp + words
				words = temp


		filtered_text = []
		for w in words:
			path = w + ".mp4"
			f = finders.find(path)
			#splitting the word if its animation is not present in database
			if not f:
				for c in w:
					filtered_text.append(c)
			#otherwise animation of word
			else:
				filtered_text.append(w)
		words = filtered_text


		return render(request,'animation.html',{'words':words,'text':text})
	else:
		return render(request,'animation.html')




def signup_view(request):
	if request.method == 'POST':
		form = UserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			login(request,user)
			# log the user in
			return redirect('animation')
	else:
		form = UserCreationForm()
	return render(request,'signup.html',{'form':form})



def login_view(request):
	if request.method == 'POST':
		form = AuthenticationForm(data=request.POST)
		if form.is_valid():
			#log in user
			user = form.get_user()
			login(request,user)
			if 'next' in request.POST:
				return redirect(request.POST.get('next'))
			else:
				return redirect('animation')
	else:
		form = AuthenticationForm()
	return render(request,'login.html',{'form':form})



def logout_view(request):
    logout(request)
    request.session.flush()  # clears all session data
    return redirect('home')




def try_translator(request):
    if request.user.is_authenticated:
        return redirect('animation')

    if request.session.get('has_used_trial'):
        messages.warning(request, "You’ve used your free trial. Please log in to continue using the translator.")
        return redirect('login')

    if request.method == 'POST':
        text = request.POST.get('sen')
        request.session['has_used_trial'] = True  # 🔐 Lock the trial after first use

        url = "https://text-translator2.p.rapidapi.com/translate"
        headers = {
            "content-type": "application/x-www-form-urlencoded",
            "X-RapidAPI-Key": "0f491a5108mshbe7b62a9976bafbp15461ejsn7894515d0926",
            "X-RapidAPI-Host": "text-translator2.p.rapidapi.com",
        }
        data = {
            "source_language": "auto",
            "target_language": "en",
            "text": text,
        }
        response = requests.post(url, data=data, headers=headers)
        translation = response.json()
        text = translation["data"]["translatedText"]
        print("Translated text = ",text)

        text.lower()
        words = word_tokenize(text)
        tagged = nltk.pos_tag(words)

        tense = {"future": 0, "present": 0, "past": 0, "present_continuous": 0}
        for word, tag in tagged:
            if tag == "MD":
                tense["future"] += 1
            elif tag in ["VBP", "VBZ", "VBG"]:
                tense["present"] += 1
            elif tag in ["VBD", "VBN"]:
                tense["past"] += 1
            if tag == "VBG":
                tense["present_continuous"] += 1

        stop_words = set([...])  # Use same stopword list as in your animation_view

        lr = WordNetLemmatizer()
        filtered_text = []
        for w, p in zip(words, tagged):
            if w not in stop_words:
                if p[1] in ['VBG', 'VBD', 'VBZ', 'VBN', 'NN']:
                    filtered_text.append(lr.lemmatize(w, pos='v'))
                elif p[1] in ['JJ', 'JJR', 'JJS', 'RBR', 'RBS']:
                    filtered_text.append(lr.lemmatize(w, pos='a'))
                else:
                    filtered_text.append(lr.lemmatize(w))

        words = ['Me' if w == 'I' else w for w in filtered_text]

        probable_tense = max(tense, key=tense.get)

        if probable_tense == "past" and tense["past"] >= 1:
            words = ["Before"] + words
        elif probable_tense == "future" and tense["future"] >= 1:
            if "Will" not in words:
                words = ["Will"] + words
        elif probable_tense == "present" and tense["present_continuous"] >= 1:
            words = ["Now"] + words

        final_words = []
        for w in words:
            path = w + ".mp4"
            f = finders.find(path)
            if not f:
                for c in w:
                    final_words.append(c)
            else:
                final_words.append(w)

        return render(request, 'animation.html', {'words': final_words, 'text': text})
    
    # First-time GET request
    return render(request, 'animation.html')


import subprocess
import webbrowser
from django.http import HttpResponseRedirect

import subprocess

def launch_isl_to_speech_app(request):
    try:
        subprocess.Popen(
            ["uvicorn", "main:app", "--port", "8000"],
            cwd=r"C:\Users\ROHIT\ISL2Speech\Designathon",  # use raw string for Windows path
            shell=True
        )

        return HttpResponseRedirect("http://127.0.0.1:8000")

    except Exception as e:
        return JsonResponse({"status": f"❌ Failed to launch: {str(e)}"})




