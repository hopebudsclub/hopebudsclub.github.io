"""Génère les pages des grands événements : evenements/<nom>/index.html, et les cartes de la page d'accueil.

    python tools/build-events.py

Pour modifier un texte, une date ou une légende : changez EVENTS ci-dessous, puis relancez la commande.
Pour ajouter des photos : déposez <NN>.jpg (grande, 1280 px max) et <NN>-sm.jpg (640 px max) dans
img/evenements/<nom>/, ajoutez leur légende dans « photos » et leur numéro dans l'édition voulue.
Les textes existent toujours en français (fr) et en anglais (en).
"""
import html
import json
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://hopebudsclub.github.io/'
VERSION = '20261211c'  # à changer quand evenement.js ou evenements.css change (les navigateurs rechargent alors)

PLACE = {'@type': 'Place', 'name': 'Faculté des Sciences, Université d’Alger 1',
         'address': {'@type': 'PostalAddress', 'streetAddress': '2 rue Didouche Mourad', 'addressLocality': 'Alger', 'addressCountry': 'DZ'}}

EVENTS = [
    {
        'slug': 'shades-of-hope', 'accent': 'hope', 'title': 'Shades of Hope',
        'sub': {'fr': 'Octobre Rose & Novembre Bleu', 'en': 'Pink October & Blue November'},
        'kicker': {'fr': 'Sensibilisation santé · chaque automne', 'en': 'Health awareness · every autumn'},
        'teaser': {'fr': 'Conférences, témoignages et stands contre les cancers du sein et de la prostate.',
                   'en': 'Talks, testimonies and stands against breast and prostate cancer.'},
        'seo': 'Shades of Hope, la journée du Hope Buds Club pour Octobre Rose et Novembre Bleu : conférences, témoignages et stands de sensibilisation aux cancers du sein et de la prostate, à la Faculté des Sciences d’Alger 1.',
        'lead': {'fr': 'Chaque automne, le club consacre une journée entière à la sensibilisation aux cancers du sein et de la prostate.',
                 'en': 'Every autumn, the club devotes a whole day to breast and prostate cancer awareness.'},
        'lead2': {'fr': 'Conférences, témoignages, stands et ateliers : Shades of Hope rappelle que derrière chaque ruban il y a une histoire, et que le dépistage précoce sauve des vies. Le club organise ces journées d’Octobre Rose depuis 2023.',
                  'en': 'Talks, testimonies, stands and workshops: Shades of Hope reminds us that behind every ribbon there is a story, and that early detection saves lives. The club has been holding these Pink October days since 2023.'},
        'facts': [
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': 'En novembre, chaque année', 'en': 'Every November'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Faculté des Sciences, Université d’Alger 1', 'en': 'Faculty of Sciences, University of Algiers 1'}),
            ('🎗️', {'fr': 'Au programme', 'en': 'Programme'}, {'fr': 'Conférences, témoignages, stands de sensibilisation et ateliers', 'en': 'Talks, testimonies, awareness stands and workshops'}),
            ('🤝', {'fr': 'Avec', 'en': 'With'}, {'fr': 'L’association El Sanad pour les malades du cancer et CMC Ennour', 'en': 'The El Sanad association for cancer patients and CMC Ennour'}),
        ],
        'editions': [
            {'year': '2026', 'date': {'fr': 'Mardi 17 novembre 2026', 'en': 'Tuesday 17 November 2026'}, 'iso': '2026-11-17',
             'place': {'fr': 'Amphithéâtre Chellali et bloc des Lettres', 'en': 'Chellali Amphitheatre and Letters block'},
             'text': [{'fr': 'Le thème de l’année : regarder au-delà des rubans. Octobre Rose et Novembre Bleu créent-ils une vraie prise de conscience, ou se contente-t-on de porter les symboles ? Pour y répondre, deux conférences : l’expertise d’une médecin, puis le témoignage bouleversant d’une patiente.',
                       'en': 'This year’s theme: looking beyond the ribbons. Do Pink October and Blue November create real awareness, or do we just wear the symbols? To answer, two talks: a doctor’s medical expertise, then a patient’s moving testimony.'},
                      {'fr': 'L’après-midi, la cour s’est remplie de stands : mur de messages d’espoir, rubans au crochet, cadres photo et conseils de dépistage.',
                       'en': 'In the afternoon, the courtyard filled with stands: a wall of messages of hope, crochet ribbons, photo frames and screening advice.'}],
             'prog': [('09:00', {'fr': 'Ouverture', 'en': 'Opening'}), ('09:30', {'fr': 'Première conférence', 'en': 'First talk'}),
                      ('10:30', {'fr': 'Deuxième conférence', 'en': 'Second talk'}), ('11:30', {'fr': 'Hommages', 'en': 'Honouring'}),
                      ('12:00', {'fr': 'Ouverture des stands', 'en': 'Stands open'}), ('15:00', {'fr': 'Clôture', 'en': 'Closing'})],
             'photos': list(range(0, 14))},
            {'year': '2025', 'date': {'fr': 'Novembre 2025', 'en': 'November 2025'}, 'iso': '2025-11',
             'place': {'fr': 'Faculté des Sciences', 'en': 'Faculty of Sciences'},
             'text': [{'fr': 'Une journée de sensibilisation, de force et d’unité, avec l’association El Sanad et CMC Ennour, le soutien de Lunarea et la présence des enseignants de la faculté.',
                       'en': 'A day of awareness, strength and unity, with the El Sanad association and CMC Ennour, the support of Lunarea and the presence of the faculty’s teachers.'}],
             'photos': [14, 15, 16]},
        ],
        'photos': [
            ('The Shades of Hope 2026 team and participants on the faculty steps', 'L’équipe et les participants de Shades of Hope 2026 sur les marches de la faculté'),
            ('The pink and blue Shades of Hope banner', 'La banderole rose et bleue de Shades of Hope'),
            ('Visitors gathered around the awareness stands', 'Les visiteurs autour des stands de sensibilisation'),
            ('The wall of messages of hope', 'Le mur des messages d’espoir'),
            ('Students writing their messages', 'Des étudiantes écrivent leur message'),
            ('The club’s crochet ribbon stand', 'Le stand de rubans au crochet du club'),
            ('Two participants wearing the pink ribbon', 'Deux participantes avec le ruban rose'),
            ('Smiles in pink at the stands', 'Sourires en rose devant les stands'),
            ('The photo frames of the day', 'Les cadres photo de la journée'),
            ('The stand area in full swing', 'L’espace des stands en pleine effervescence'),
            ('The tents set up in the faculty courtyard', 'Les tentes installées dans la cour de la faculté'),
            ('A speaker during the conference', 'Un intervenant pendant la conférence'),
            ('The conference in the amphitheatre', 'La conférence dans l’amphithéâtre'),
            ('Group photo at the end of the conference', 'Photo de groupe à la fin de la conférence'),
            ('Group photo of the 2025 edition', 'Photo de groupe de l’édition 2025'),
            ('Memories of Shades of Hope 2025', 'Souvenirs de Shades of Hope 2025'),
            ('Moments from the 2025 edition', 'Moments de l’édition 2025'),
        ],
    },
    {
        'slug': 'eco-spark', 'accent': 'spark', 'title': 'ECO Spark',
        'sub': {'fr': 'Deux jours pour un campus propre', 'en': 'Two days for a cleaner campus'},
        'kicker': {'fr': 'Environnement · novembre', 'en': 'Environment · November'},
        'teaser': {'fr': 'Stands de sensibilisation puis grande campagne de nettoyage de l’université.',
                   'en': 'Awareness stands, then a big clean-up campaign across the university.'},
        'seo': 'ECO Spark, l’événement environnement du Hope Buds Club : deux jours de stands de sensibilisation et une grande campagne de nettoyage à l’Université d’Alger 1, les 29 et 30 novembre 2026.',
        'lead': {'fr': 'ECO Spark transforme la sensibilisation en action, en deux journées.',
                 'en': 'ECO Spark turns awareness into action, over two days.'},
        'lead2': {'fr': 'D’abord des stands interactifs sur la propreté et le recyclage, puis une campagne de nettoyage collective à travers l’université. Le message : la propreté n’est pas la tâche d’un agent ni d’une campagne qui s’arrête, c’est une culture que chacun peut faire vivre, sur le campus comme dans son quartier.',
                  'en': 'First, interactive stands on cleanliness and recycling, then a collective clean-up campaign across the university. The message: cleanliness isn’t one worker’s job or a campaign that ends, it’s a culture everyone can keep alive, on campus and in their own neighbourhood.'},
        'facts': [
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': '29 et 30 novembre 2026, de 11 h à 15 h', 'en': '29–30 November 2026, 11 am to 3 pm'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Fac Centrale, Université d’Alger 1', 'en': 'Central Faculty, University of Algiers 1'}),
            ('♻️', {'fr': 'Au programme', 'en': 'Programme'}, {'fr': 'Stands sur le tri et le recyclage, atelier de récupération, nettoyage du campus', 'en': 'Stands on sorting and recycling, an upcycling workshop, a campus clean-up'}),
            ('💡', {'fr': 'L’idée', 'en': 'The idea'}, {'fr': 'La théorie de la vitre brisée : un lieu propre donne envie de le garder propre', 'en': 'The broken windows theory: a clean place makes people want to keep it clean'}),
        ],
        'editions': [
            {'year': '2026', 'date': {'fr': 'Dimanche 29 et lundi 30 novembre 2026', 'en': 'Sunday 29 and Monday 30 November 2026'}, 'iso': '2026-11-29', 'end': '2026-11-30',
             'place': {'fr': 'Fac Centrale', 'en': 'Central Faculty'},
             'text': [{'fr': 'Première édition. Le premier jour, les stands ont expliqué comment un simple papier jeté peut transformer un coin propre en dépôt sauvage, et comment inverser la tendance. Le deuxième jour, gants aux mains, les membres et les étudiants ont nettoyé les espaces de la faculté.',
                       'en': 'First edition. On day one, the stands explained how a single piece of litter can turn a clean corner into a dumping spot, and how to reverse it. On day two, gloves on, members and students cleaned up the faculty grounds.'}],
             'prog': [('J1 · 11:00', {'fr': 'Stands sur le nettoyage et le recyclage', 'en': 'Stands on cleaning and recycling'}),
                      ('J2 · 11:00', {'fr': 'Campagne de nettoyage dans l’université', 'en': 'Clean-up campaign across the university'})],
             'photos': list(range(0, 10))},
        ],
        'photos': [
            ('Volunteers gathered with the waste bags they collected', 'Les bénévoles réunis avec les sacs de déchets collectés'),
            ('Group photo with the sorting bins of the awareness stands', 'Photo de groupe avec les bacs de tri des stands'),
            ('Cleaning day: the team at work on campus', 'Journée de nettoyage : l’équipe à l’œuvre sur le campus'),
            ('The day in action, gloves on', 'La journée en action, gants aux mains'),
            ('Small actions, real impact', 'Petits gestes, vrai impact'),
            ('Teamwork makes it happen', 'Le travail d’équipe fait la différence'),
            ('A cleaner space starts with us', 'Un espace propre commence par nous'),
            ('Day 1: awareness stands and sorting bins', 'Jour 1 : stands de sensibilisation et bacs de tri'),
            ('The upcycling workshop', 'L’atelier de récupération créative'),
            ('The ECO Spark poster', 'L’affiche d’ECO Spark'),
        ],
    },
    {
        'slug': 'seminaire-ethnobotanique', 'accent': 'ethno', 'title': {'fr': 'Séminaire national d’ethnobotanique', 'en': 'National Ethnobotany Seminar'},
        'sub': {'fr': 'Ethnobotanique, ethnobiologie et valorisation des substances naturelles', 'en': 'Ethnobotany, ethnobiology and the value of natural substances'},
        'kicker': {'fr': 'Science · printemps', 'en': 'Science · spring'},
        'teaser': {'fr': 'Chercheurs, enseignants et étudiants réunis autour des plantes et des savoirs.',
                   'en': 'Researchers, teachers and students brought together around plants and knowledge.'},
        'seo': 'Le Séminaire national d’ethnobotanique, ethnobiologie et valorisation des substances naturelles, à la Faculté des Sciences de l’Université d’Alger 1, avec le Hope Buds Club : 6e édition le 11 avril 2026.',
        'lead': {'fr': 'Un rendez-vous scientifique national autour des plantes et des savoirs qui les entourent.',
                 'en': 'A national scientific meeting about plants and the knowledge that surrounds them.'},
        'lead2': {'fr': 'Chercheurs, enseignants et étudiants y partagent leurs travaux sur les usages traditionnels des plantes, la biodiversité et la valorisation des ressources naturelles. Les membres du Hope Buds Club participent à son organisation, aux côtés du CNDRB et des comités scientifique et d’organisation.',
                  'en': 'Researchers, teachers and students share their work on the traditional uses of plants, biodiversity and the value of natural resources. Hope Buds Club members help organise it, alongside the CNDRB and the scientific and organising committees.'},
        'facts': [
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': 'Samedi 11 avril 2026 (6e édition)', 'en': 'Saturday 11 April 2026 (6th edition)'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Faculté des Sciences, puis le Jardin d’Essai du Hamma', 'en': 'Faculty of Sciences, then the Jardin d’Essai du Hamma'}),
            ('🔬', {'fr': 'Au programme', 'en': 'Programme'}, {'fr': 'Conférences, posters scientifiques, visite et plantation', 'en': 'Talks, scientific posters, a visit and a planting'}),
            ('🌿', {'fr': 'Depuis', 'en': 'Since'}, {'fr': 'Six éditions ; la 5e a eu lieu le 16 novembre 2024', 'en': 'Six editions; the 5th took place on 16 November 2024'}),
        ],
        'editions': [
            {'year': '2026', 'date': {'fr': 'Samedi 11 avril 2026, de 9 h à 17 h', 'en': 'Saturday 11 April 2026, 9 am to 5 pm'}, 'iso': '2026-04-11',
             'place': {'fr': 'Faculté des Sciences, Université d’Alger 1', 'en': 'Faculty of Sciences, University of Algiers 1'},
             'text': [{'fr': 'La 6e édition rendait hommage au Dr Abderrahmane Benkhalifa. Toute la journée, conférences et sessions de posters ont montré la richesse des ressources naturelles, de leur intérêt scientifique à leurs usages culturels.',
                       'en': 'The 6th edition paid tribute to Dr Abderrahmane Benkhalifa. All day long, talks and poster sessions showed the richness of natural resources, from their scientific interest to their cultural uses.'},
                      {'fr': 'Une seconde journée au Jardin d’Essai du Hamma a permis d’explorer la diversité végétale, avec une plantation symbolique en hommage à une vie consacrée au savoir et à sa transmission.',
                       'en': 'A second day at the Jardin d’Essai du Hamma explored plant diversity, with a symbolic planting in tribute to a life devoted to knowledge and passing it on.'}],
             'photos': list(range(0, 14))},
        ],
        'photos': [
            ('Participants of the 6th National Ethnobotany Seminar', 'Les participants du 6e Séminaire national d’ethnobotanique'),
            ('Opening talk of the seminar', 'Conférence d’ouverture du séminaire'),
            ('Speakers and audience in the amphitheatre', 'Intervenants et public dans l’amphithéâtre'),
            ('A presentation on a medicinal plant', 'Une présentation sur une plante médicinale'),
            ('An attentive audience', 'Un public attentif'),
            ('The scientific poster session', 'La session de posters scientifiques'),
            ('Reading the research posters', 'Lecture des posters de recherche'),
            ('Awarding of certificates', 'Remise des attestations'),
            ('Closing of the seminar', 'Clôture du séminaire'),
            ('The organising team', 'L’équipe d’organisation'),
            ('The Hope Buds Club members behind the day', 'Les membres du Hope Buds Club derrière la journée'),
            ('Day 2 at the Jardin d’Essai du Hamma', 'Jour 2 au Jardin d’Essai du Hamma'),
            ('Exploring plant diversity', 'À la découverte de la diversité végétale'),
            ('Poster of the 6th National Ethnobotany Seminar', 'L’affiche du 6e Séminaire national d’ethnobotanique'),
        ],
    },
    {
        'slug': 'terres-et-traditions', 'accent': 'terres', 'title': 'Terres & Traditions',
        'sub': {'fr': 'Patrimoine, nature et nouvel an agraire', 'en': 'Heritage, nature and the agrarian new year'},
        'kicker': {'fr': 'Patrimoine · février – mars', 'en': 'Heritage · February – March'},
        'teaser': {'fr': 'Stands culturels, bijoux traditionnels, conférences et plantations. Anciennement Tafsut.',
                   'en': 'Cultural stands, traditional jewellery, talks and planting. Formerly Tafsut.'},
        'seo': 'Terres & Traditions (anciennement Tafsut), la fête du patrimoine et de la nature du Hope Buds Club : stands culturels, bijoux traditionnels algériens, conférences et plantations à l’Université d’Alger 1.',
        'lead': {'fr': 'Chaque année, le club célèbre le patrimoine algérien et le renouveau de la nature.',
                 'en': 'Every year, the club celebrates Algerian heritage and the renewal of nature.'},
        'lead2': {'fr': 'Stands culturels, bijoux et savoir-faire traditionnels, conférences, et toujours une plantation pour laisser une trace vivante sur le campus. Née en 2025 sous le nom de Tafsut, la fête du printemps, elle est devenue Terres & Traditions en 2026.',
                  'en': 'Cultural stands, traditional jewellery and crafts, talks, and always a planting session to leave a living mark on campus. Born in 2025 as Tafsut, the spring festival, it became Terres & Traditions in 2026.'},
        'facts': [
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': 'Entre février et mars, chaque année', 'en': 'Between February and March, every year'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Fac Centrale : bibliothèque, amphithéâtre et jardin botanique', 'en': 'Central Faculty: library, amphitheatre and botanical garden'}),
            ('🏺', {'fr': 'Au programme', 'en': 'Programme'}, {'fr': 'Stands, expositions, ateliers, conférences et plantation', 'en': 'Stands, exhibitions, workshops, talks and planting'}),
            ('🌱', {'fr': 'L’esprit', 'en': 'The spirit'}, {'fr': 'Connaissance, héritage et durabilité', 'en': 'Knowledge, heritage and sustainability'}),
        ],
        'editions': [
            {'year': '2026', 'name': 'Terres & Traditions', 'date': {'fr': 'Dimanche 15 et mardi 17 février 2026', 'en': 'Sunday 15 and Tuesday 17 February 2026'}, 'iso': '2026-02-15', 'end': '2026-02-17',
             'place': {'fr': 'Devant la bibliothèque centrale et amphithéâtre Ben Baatouche', 'en': 'In front of the central library and Ben Baatouche Amphitheatre'},
             'text': [{'fr': 'Le premier jour, devant la bibliothèque centrale, des stands éducatifs et culturels, ainsi qu’un atelier et une exposition de bijoux traditionnels algériens.',
                       'en': 'On day one, in front of the central library: educational and cultural stands, plus a workshop and an exhibition of traditional Algerian jewellery.'},
                      {'fr': 'Le second jour, des conférences d’un avocat et de professeurs, puis une plantation dans le jardin botanique de la faculté, suivie de la présentation des jardins.',
                       'en': 'On day two: talks by a lawyer and professors, then a planting session in the faculty’s botanical garden and a presentation of the gardens.'}],
             'photos': list(range(0, 10))},
            {'year': '2025', 'name': 'Tafsut', 'date': {'fr': 'Mercredi 12 et jeudi 13 mars 2025', 'en': 'Wednesday 12 and Thursday 13 March 2025'}, 'iso': '2025-03-12', 'end': '2025-03-13',
             'place': {'fr': 'Jardin botanique et parvis de la bibliothèque, Fac Centrale', 'en': 'Botanical garden and library forecourt, Central Faculty'},
             'text': [{'fr': 'Tafsut, « l’éveil du printemps », a célébré le printemps agraire, symbole du renouveau et des cycles agricoles en Algérie. Au jardin botanique : une conférence en plein air, puis la plantation d’un ginkgo biloba, d’hibiscus et d’une nouvelle culture de millet.',
                       'en': 'Tafsut, “the awakening of spring”, celebrated the agrarian spring, a symbol of renewal and of farming cycles in Algeria. In the botanical garden: an open-air talk, then the planting of a ginkgo biloba, hibiscus and a new crop of millet.'},
                      {'fr': 'Le lendemain, devant la bibliothèque : stands, expositions d’artisanat et de traditions, et de nouvelles plantations.',
                       'en': 'The next day, in front of the library: stands, exhibitions of crafts and traditions, and more planting.'}],
             'prog': [('J1 · 12:30', {'fr': 'Ouverture au jardin botanique', 'en': 'Opening in the botanical garden'}),
                      ('J1 · 13:00', {'fr': 'Conférences en plein air', 'en': 'Open-air talks'}),
                      ('J1 · 14:30', {'fr': 'Plantation et sensibilisation', 'en': 'Planting and awareness'}),
                      ('J2 · 09:00', {'fr': 'Stands et expositions', 'en': 'Stands and exhibitions'}),
                      ('J2 · 13:30', {'fr': 'Plantation et clôture', 'en': 'Planting and closing'})],
             'photos': list(range(10, 19))},
        ],
        'photos': [
            ('The Terres & Traditions 2026 team in the botanical garden', 'L’équipe de Terres & Traditions 2026 au jardin botanique'),
            ('The team on stage on day two', 'L’équipe sur scène le deuxième jour'),
            ('Unity and teamwork in traditional dress', 'Unité et esprit d’équipe en tenues traditionnelles'),
            ('Students in traditional Algerian outfits', 'Des étudiants en tenues traditionnelles algériennes'),
            ('Traditional Algerian jewellery on display', 'Bijoux traditionnels algériens exposés'),
            ('Crafts and colours at the stands', 'Artisanat et couleurs aux stands'),
            ('The cultural stands in front of the library', 'Les stands culturels devant la bibliothèque'),
            ('Day two group photo', 'Photo de groupe du deuxième jour'),
            ('The planting session in the faculty garden', 'La plantation dans le jardin de la faculté'),
            ('Roots and young plants', 'Racines et jeunes plants'),
            ('Tafsut 2025 participants in the botanical garden', 'Les participants de Tafsut 2025 au jardin botanique'),
            ('Smiles after the planting', 'Sourires après la plantation'),
            ('Hands still covered in soil', 'Les mains encore pleines de terre'),
            ('Hands joined around the freshly planted soil', 'Des mains réunies autour de la terre plantée'),
            ('The Tafsut team at the stands', 'L’équipe de Tafsut aux stands'),
            ('Good spirits behind the stands', 'La bonne humeur derrière les stands'),
            ('Group photo on the last day of Tafsut', 'Photo de groupe le dernier jour de Tafsut'),
            ('Tafsut, day two: traditional crafts', 'Tafsut, deuxième jour : l’artisanat traditionnel'),
            ('Dolls, pottery and traditional objects', 'Poupées, poteries et objets traditionnels'),
        ],
    },
    {
        'slug': 'iftar', 'accent': 'iftar', 'title': {'fr': 'L’Iftar de la faculté', 'en': 'The Faculty Iftar'},
        'sub': {'fr': 'Le grand repas partagé du Ramadan', 'en': 'The big shared meal of Ramadan'},
        'kicker': {'fr': 'Solidarité · Ramadan', 'en': 'Solidarity · Ramadan'},
        'teaser': {'fr': 'Les clubs de la faculté réunissent étudiants et enseignants autour d’un grand iftar.',
                   'en': 'The faculty’s clubs bring students and teachers together for a big iftar.'},
        'seo': 'L’Iftar de la Faculté des Sciences de l’Université d’Alger 1, organisé chaque Ramadan par les clubs scientifiques dont le Hope Buds Club : longues tables, partage et solidarité.',
        'lead': {'fr': 'Pendant le Ramadan, les clubs scientifiques de la faculté offrent un grand iftar aux étudiants.',
                 'en': 'During Ramadan, the faculty’s science clubs host a big iftar for students.'},
        'lead2': {'fr': 'De longues tables dressées dans le jardin de la faculté, des étudiants et des enseignants réunis pour rompre le jeûne, puis une soirée de discussions et d’animations : un moment de partage et de fraternité. Le Hope Buds Club l’organise avec les autres clubs et l’administration.',
                  'en': 'Long tables set in the faculty garden, students and teachers breaking the fast together, then an evening of talks and entertainment: a moment of sharing and togetherness. Hope Buds Club organises it with the other clubs and the administration.'},
        'facts': [
            ('🌙', {'fr': 'Quand', 'en': 'When'}, {'fr': 'Pendant le Ramadan, chaque année', 'en': 'During Ramadan, every year'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Faculté des Sciences, Fac Centrale', 'en': 'Faculty of Sciences, Central Faculty'}),
            ('🤝', {'fr': 'Avec', 'en': 'With'}, {'fr': 'Les clubs scientifiques de la faculté et l’administration', 'en': 'The faculty’s science clubs and the administration'}),
            ('💛', {'fr': 'Merci', 'en': 'Thanks'}, {'fr': 'À nos sponsors, qui rendent ce repas possible', 'en': 'To our sponsors, who make this meal possible'}),
        ],
        'editions': [
            {'year': '2026', 'date': {'fr': 'Mars 2026', 'en': 'March 2026'}, 'iso': '2026-03',
             'place': {'fr': 'Jardin de la Faculté des Sciences', 'en': 'Faculty of Sciences garden'},
             'text': [{'fr': 'Une journée d’unité et de partage au cœur de la Faculté des Sciences, avec tous ses clubs. Merci à nos sponsors Ifri, Tala Assurances et Ramy, et au restaurant San Pedro pour le service traiteur.',
                       'en': 'A day of unity and sharing at the heart of the Faculty of Sciences, with all its clubs. Thanks to our sponsors Ifri, Tala Assurances and Ramy, and to San Pedro restaurant for the catering.'}],
             'photos': list(range(0, 10))},
            {'year': '2025', 'date': {'fr': 'Mars 2025', 'en': 'March 2025'}, 'iso': '2025-03',
             'place': {'fr': 'Faculté des Sciences', 'en': 'Faculty of Sciences'},
             'text': [{'fr': 'Organisé par les sept clubs scientifiques de la faculté, sous la supervision de l’administration, dans un esprit de fraternité et d’entraide. Merci à Lesieur, Saidal, Merinal, la CAAT, Darine Catering et Tine Sweet Cakes.',
                       'en': 'Organised by the faculty’s seven science clubs, under the supervision of the administration, in a spirit of fellowship and mutual support. Thanks to Lesieur, Saidal, Merinal, CAAT, Darine Catering and Tine Sweet Cakes.'}],
             'photos': list(range(10, 18))},
        ],
        'photos': [
            ('Big group photo at Iftar 2026', 'Grande photo de groupe de l’Iftar 2026'),
            ('Long tables set in the faculty garden', 'Les longues tables dressées dans le jardin de la faculté'),
            ('The tables under the palm trees before sunset', 'Les tables sous les palmiers avant le coucher du soleil'),
            ('Everything is ready to break the fast', 'Tout est prêt pour la rupture du jeûne'),
            ('Students gathered around the table', 'Des étudiants réunis autour de la table'),
            ('The garden full of guests', 'Le jardin rempli d’invités'),
            ('Laughter around the iftar table', 'Des rires autour de la table de l’iftar'),
            ('The evening goes on under the lights', 'La soirée continue sous les lumières'),
            ('The evening’s entertainment', 'L’animation de la soirée'),
            ('Organisers welcoming the guests', 'Les organisatrices accueillent les invités'),
            ('Iftar 2025 in the faculty hall', 'L’Iftar 2025 dans le hall de la faculté'),
            ('The faculty’s guests of honour', 'Les invités d’honneur de la faculté'),
            ('Students sharing the meal', 'Des étudiantes partagent le repas'),
            ('A generous iftar plate', 'Une assiette d’iftar bien garnie'),
            ('Volunteers bringing the meals', 'Les bénévoles apportent les repas'),
            ('Organisers of Iftar 2025', 'Des organisateurs de l’Iftar 2025'),
            ('The evening talk', 'La discussion de la soirée'),
            ('The audience of the open-air evening', 'Le public de la soirée en plein air'),
        ],
    },
    {
        'slug': 'sorties-nature', 'accent': 'nature', 'title': {'fr': 'Sorties nature', 'en': 'Nature trips'},
        'sub': {'fr': 'Explorer l’Algérie, de Miliana au Djurdjura', 'en': 'Exploring Algeria, from Miliana to the Djurdjura'},
        'kicker': {'fr': 'Terrain · toute l’année', 'en': 'Fieldwork · all year'},
        'teaser': {'fr': 'Miliana, Tikjda, Chréa : forêts, jardins botaniques et patrimoine, sur le terrain.',
                   'en': 'Miliana, Tikjda, Chréa: forests, botanical gardens and heritage, out in the field.'},
        'seo': 'Les sorties nature du Hope Buds Club : Miliana, Tikjda dans le Djurdjura, Chréa… forêts de cèdres, jardins botaniques, biodiversité et patrimoine algérien.',
        'lead': {'fr': 'Pour protéger la nature, il faut d’abord la voir de près.',
                 'en': 'To protect nature, you first have to see it up close.'},
        'lead2': {'fr': 'Plusieurs fois par an, le club part sur le terrain : jardins botaniques, forêts de cèdres, parcs nationaux et villes historiques. Toujours avec des professeurs et des guides locaux, pour apprendre en marchant.',
                  'en': 'Several times a year, the club heads out into the field: botanical gardens, cedar forests, national parks and historic towns. Always with professors and local guides, to learn along the way.'},
        'facts': [
            ('🥾', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Miliana, Tikjda (Djurdjura), Chréa…', 'en': 'Miliana, Tikjda (Djurdjura), Chréa…'}),
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': 'Plusieurs sorties par an', 'en': 'Several trips a year'}),
            ('🧭', {'fr': 'Avec', 'en': 'With'}, {'fr': 'Des professeurs de la faculté et des guides locaux', 'en': 'Faculty professors and local guides'}),
            ('🔎', {'fr': 'On y apprend', 'en': 'What we learn'}, {'fr': 'Botanique, faune, histoire et patrimoine', 'en': 'Botany, wildlife, history and heritage'}),
        ],
        'editions': [
            {'year': '2026', 'name': 'Miliana', 'date': {'fr': 'Été 2026', 'en': 'Summer 2026'},
             'place': {'fr': 'Miliana, wilaya d’Aïn Defla', 'en': 'Miliana, Aïn Defla province'},
             'text': [{'fr': 'Retour à Miliana : une champignonnière, le jardin botanique et ses étals de plantes, des points de vue à couper le souffle et des siècles d’histoire. Un voyage qui rappelle la richesse et la beauté de notre pays.',
                       'en': 'Back to Miliana: a mushroom farm, the botanical garden and its plant stalls, breathtaking viewpoints and centuries of history. A trip that reminded us how rich and beautiful our country is.'}],
             'photos': list(range(25, 31))},
            {'year': '2026', 'name': 'Chréa', 'date': {'fr': 'Juin 2026', 'en': 'June 2026'}, 'iso': '2026-06',
             'place': {'fr': 'Parc national de Chréa, Blida', 'en': 'Chréa National Park, Blida'},
             'text': [{'fr': 'Dans le parc national de Chréa, les membres ont documenté les espèces croisées en chemin : le cèdre de l’Atlas, le lin blanc, la scabieuse pourpre, la rose toujours verte, des fougères… et même le staphylin odorant.',
                       'en': 'In Chréa National Park, members documented the species they met along the way: the Atlas cedar, white flax, the pincushion flower, the evergreen rose, ferns… and even the devil’s coach horse beetle.'}],
             'photos': list(range(18, 25))},
            {'year': '2025', 'name': 'Tikjda', 'date': {'fr': 'Novembre 2025', 'en': 'November 2025'}, 'iso': '2025-11',
             'place': {'fr': 'Parc national du Djurdjura', 'en': 'Djurdjura National Park'},
             'text': [{'fr': 'Première étape au musée de la nature du parc national du Djurdjura, avec ses spécimens rares et sa faune préservée. Puis une randonnée dans les forêts de cèdres de Tikjda, guidée par un professeur de la faculté.',
                       'en': 'First stop: the Djurdjura National Park nature museum, with its rare specimens and preserved wildlife. Then a hike through the cedar forests of Tikjda, guided by a faculty professor.'}],
             'photos': list(range(0, 8))},
            {'year': '2025', 'name': 'Miliana', 'date': {'fr': 'Dimanche 18 mai 2025', 'en': 'Sunday 18 May 2025'}, 'iso': '2025-05-18',
             'place': {'fr': 'Miliana, wilaya d’Aïn Defla', 'en': 'Miliana, Aïn Defla province'},
             'text': [{'fr': 'Une journée pour découvrir le jardin botanique de Miliana, l’armurerie de l’Émir Abdelkader, le théâtre Mahfoud Tihari et les ruelles de la vieille ville, de l’histoire numide à aujourd’hui.',
                       'en': 'A day to discover Miliana’s botanical garden, Emir Abdelkader’s arms factory, the Mahfoud Tihari theatre and the old town’s streets, from Numidian history to the present day.'}],
             'photos': list(range(8, 18))},
        ],
        'photos': [
            ('The club in Tikjda, in the Djurdjura mountains', 'Le club à Tikjda, dans les montagnes du Djurdjura'),
            ('Group photo in front of the cedar forest', 'Photo de groupe devant la forêt de cèdres'),
            ('Under an ancient cedar', 'Sous un cèdre centenaire'),
            ('Hiking among the cedars of Tikjda', 'Randonnée parmi les cèdres de Tikjda'),
            ('A bird of prey at the Djurdjura nature museum', 'Un rapace au musée de la nature du Djurdjura'),
            ('The cedar forest of Tikjda', 'La forêt de cèdres de Tikjda'),
            ('A break in the forest', 'Une pause dans la forêt'),
            ('Smiles in front of the mountains', 'Sourires face aux montagnes'),
            ('In front of Miliana’s clock tower', 'Devant la tour de l’horloge de Miliana'),
            ('Walking through Miliana’s old town', 'Dans les ruelles de la vieille ville de Miliana'),
            ('Miliana’s botanical garden', 'Le jardin botanique de Miliana'),
            ('Group photo in the botanical garden', 'Photo de groupe au jardin botanique'),
            ('A ginkgo leaf in the hand', 'Une feuille de ginkgo dans la main'),
            ('A mushroom on a tree trunk', 'Un champignon sur un tronc d’arbre'),
            ('Emir Abdelkader’s arms factory', 'L’armurerie de l’Émir Abdelkader'),
            ('The courtyard of the historic site', 'La cour du site historique'),
            ('The club in front of the historic arches', 'Le club devant les arcades historiques'),
            ('A selfie to remember Miliana', 'Un selfie souvenir à Miliana'),
            ('Atlas cedar (Cedrus atlantica) in Chréa', 'Cèdre de l’Atlas (Cedrus atlantica) à Chréa'),
            ('White flax seen in Chréa', 'Lin blanc observé à Chréa'),
            ('Pincushion flower (Scabiosa atropurpurea)', 'Scabieuse pourpre (Scabiosa atropurpurea)'),
            ('Devil’s coach horse beetle (Ocypus olens)', 'Staphylin odorant (Ocypus olens)'),
            ('Evergreen rose (Rosa sempervirens)', 'Rose toujours verte (Rosa sempervirens)'),
            ('A fern on the forest floor', 'Une fougère dans le sous-bois'),
            ('Memories of the Chréa trip', 'Souvenirs de la sortie à Chréa'),
            ('The club at a mushroom farm near Miliana', 'Le club dans une champignonnière près de Miliana'),
            ('Mushrooms growing in their bags', 'Des champignons en pleine pousse'),
            ('Plant stalls in the botanical garden', 'Les étals de plantes du jardin botanique'),
            ('Overlooking the botanical garden', 'Vue sur le jardin botanique'),
            ('Miliana’s clock tower', 'La tour de l’horloge de Miliana'),
            ('Forever in our hearts, Miliana', 'Miliana, pour toujours dans nos cœurs'),
        ],
    },
    {
        'slug': 'ceremonie-diplomes', 'accent': 'grad', 'title': {'fr': 'Cérémonie de fin d’études', 'en': 'Graduation ceremony'},
        'sub': {'fr': 'Licence et Master, département SNV', 'en': 'Bachelor’s and Master’s, SNV department'},
        'kicker': {'fr': 'Célébration · juillet', 'en': 'Celebration · July'},
        'teaser': {'fr': 'Toques en l’air : la remise des diplômes des promotions de licence et de master SNV.',
                   'en': 'Caps in the air: the diploma ceremony for the SNV bachelor’s and master’s classes.'},
        'seo': 'La cérémonie de fin d’études des licences et masters SNV de la Faculté des Sciences, Université d’Alger 1, co-organisée par le Hope Buds Club : promotions 2025 et 2026.',
        'lead': {'fr': 'Chaque été, le club aide à organiser la remise des diplômes du département des Sciences de la nature et de la vie.',
                 'en': 'Every summer, the club helps organise the diploma ceremony of the Natural and Life Sciences department.'},
        'lead2': {'fr': 'Un moment de fierté et d’émotion pour les diplômés de licence et de master, leurs familles et leurs enseignants : discours, remise des diplômes et, pour finir, les toques lancées en l’air.',
                  'en': 'A moment of pride and emotion for bachelor’s and master’s graduates, their families and their teachers: speeches, diplomas and, to finish, caps thrown in the air.'},
        'facts': [
            ('🎓', {'fr': 'Pour', 'en': 'For'}, {'fr': 'Les diplômés de licence (L3) et de master (M2) SNV', 'en': 'SNV bachelor’s (L3) and master’s (M2) graduates'}),
            ('📅', {'fr': 'Quand', 'en': 'When'}, {'fr': 'En juillet, chaque année', 'en': 'Every July'}),
            ('📍', {'fr': 'Où', 'en': 'Where'}, {'fr': 'Les amphithéâtres de la Fac Centrale', 'en': 'The amphitheatres of the Central Faculty'}),
            ('🤝', {'fr': 'Avec', 'en': 'With'}, {'fr': 'Le département SNV et des clubs partenaires', 'en': 'The SNV department and partner clubs'}),
        ],
        'editions': [
            {'year': '2026', 'date': {'fr': 'Dimanche 26 (Master) et lundi 27 juillet 2026 (Licence)', 'en': 'Sunday 26 (Master’s) and Monday 27 July 2026 (Bachelor’s)'}, 'iso': '2026-07-26', 'end': '2026-07-27',
             'place': {'fr': 'Amphithéâtre Ampère', 'en': 'Ampère Amphitheatre'},
             'text': [{'fr': 'Deux cérémonies pour la promotion 2026 : le master le dimanche, la licence le lundi, organisées avec le club BioConnect. Bravo à tous nos diplômés : ce n’est que le début.',
                       'en': 'Two ceremonies for the class of 2026: master’s on Sunday, bachelor’s on Monday, organised with the BioConnect club. Congratulations to all our graduates: this is only the beginning.'}],
             'photos': list(range(0, 9))},
            {'year': '2025', 'date': {'fr': 'Juillet 2025', 'en': 'July 2025'}, 'iso': '2025-07',
             'place': {'fr': 'Fac Centrale', 'en': 'Central Faculty'},
             'text': [{'fr': 'La promotion 2024/2025 de licence et de master, célébrée avec l’Open Source Club, le personnel du département SNV et le soutien de Techno Stationery.',
                       'en': 'The 2024/2025 bachelor’s and master’s classes, celebrated with the Open Source Club, the SNV department staff and the support of Techno Stationery.'}],
             'photos': list(range(9, 17))},
        ],
        'photos': [
            ('Bachelor’s graduates throwing their caps, class of 2026', 'Les diplômés de licence lancent leur toque, promotion 2026'),
            ('An emotional hug on stage', 'Une accolade émue sur scène'),
            ('A graduate receives her stole', 'Une diplômée reçoit son étole'),
            ('A graduate’s speech', 'Le discours d’une diplômée'),
            ('The cap ceremony', 'La remise de la toque'),
            ('Hugs and congratulations', 'Embrassades et félicitations'),
            ('Proud graduates in the audience', 'Des diplômés fiers dans le public'),
            ('A packed amphitheatre', 'Un amphithéâtre comble'),
            ('Master’s diplomas handed out', 'Remise des diplômes de master'),
            ('Caps in the air, class of 2025', 'Toques en l’air, promotion 2025'),
            ('Graduates of 2024/2025', 'Les diplômés de 2024/2025'),
            ('The amphitheatre celebrating', 'L’amphithéâtre en fête'),
            ('A master’s diploma handed out', 'Remise d’un diplôme de master'),
            ('A moment of emotion', 'Un moment d’émotion'),
            ('A graduate and her teacher', 'Une diplômée et son enseignant'),
            ('Applause in the amphitheatre', 'Les applaudissements de l’amphithéâtre'),
            ('Bachelor’s graduates of 2025', 'Les diplômés de licence 2025'),
        ],
    },
]

THEME_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><defs><mask id="moonMask"><rect width="24" height="24" fill="#fff"/>'
             '<circle class="mc" cx="30" cy="-6" r="7" fill="#000"/></mask></defs><circle class="core" cx="12" cy="12" r="5" mask="url(#moonMask)"/>'
             '<g class="rays" stroke-width="1.8" stroke-linecap="round">'
             + ''.join('<line x1="12" y1="1.8" x2="12" y2="4.2" transform="rotate(%d 12 12)"/>' % a for a in range(0, 360, 45))
             + '</g></svg>')
CSP = ("default-src 'none'; script-src {s}theme.js {s}evenements/evenement.js; style-src {s}fonts/fonts.css {s}evenements/evenements.css; "
       "font-src {s}fonts/; img-src {s}img/; connect-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'; frame-src 'none'; "
       "worker-src {s}sw.js; manifest-src {s}manifest.webmanifest; media-src 'none'; upgrade-insecure-requests").format(s=SITE)


def e(s):
    return html.escape(s, quote=True)


def t(d, tag='span'):
    """A text in both languages: only the chosen one is shown (see evenements.css)."""
    if isinstance(d, str):
        return e(d)
    return '<%s data-lang="fr">%s</%s><%s data-lang="en">%s</%s>' % (tag, e(d['fr']), tag, tag, e(d['en']), tag)


def fr(d):
    return d if isinstance(d, str) else d['fr']


def jpeg_size(path):
    with open(path, 'rb') as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], 'big')
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], 'big'), int.from_bytes(data[i + 5:i + 7], 'big')
        i += 2 + length
    raise ValueError(path)


def photo_paths(ev, n):
    base = 'img/evenements/%s/%02d' % (ev['slug'], n)
    lg, sm = base + '.jpg', base + '-sm.jpg'
    return lg, sm, jpeg_size(os.path.join(ROOT, lg)), jpeg_size(os.path.join(ROOT, sm))


def ed_key(ed):
    """Identifiant d'une édition dans la page : « 2026 », ou « 2026-chrea » quand elle a un nom."""
    if not ed.get('name'):
        return ed['year']
    name = unicodedata.normalize('NFKD', ed['name']).encode('ascii', 'ignore').decode().lower()
    return '%s-%s' % (ed['year'], re.sub(r'[^a-z0-9]+', '-', name).strip('-'))


def gallery(ev, nums):
    out = []
    for n in nums:
        lg, sm, (lw, lh), (sw, sh) = photo_paths(ev, n)
        en_alt, fr_alt = ev['photos'][n]
        out.append('<a class="ph rv" href="../../%s" data-w="%d" data-h="%d"><img src="../../%s" width="%d" height="%d" loading="lazy" decoding="async" alt="%s" data-alt-fr="%s" data-alt-en="%s"><span class="zoom" aria-hidden="true">⤢</span></a>'
                   % (lg, lw, lh, sm, sw, sh, e(fr_alt), e(fr_alt), e(en_alt)))
    return '\n        '.join(out)


def jsonld(ev):
    cover = SITE + 'img/evenements/%s/00.jpg' % ev['slug']
    org = {'@type': 'Organization', 'name': 'Hope Buds Club', 'url': SITE}
    subs = []
    for ed in ev['editions']:
        if not ed.get('iso'):
            continue
        name = '%s %s' % (ed.get('name', fr(ev['title'])), ed['year'])
        s = {'@type': 'Event', 'name': name, 'startDate': ed['iso'], 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
             'eventStatus': 'https://schema.org/EventScheduled', 'location': PLACE, 'organizer': org, 'image': cover}
        if ed.get('end'):
            s['endDate'] = ed['end']
        subs.append(s)
    data = {'@context': 'https://schema.org', '@type': 'EventSeries', 'name': fr(ev['title']), 'description': ev['seo'],
            'url': SITE + 'evenements/%s/' % ev['slug'], 'image': cover, 'organizer': org, 'subEvent': subs}
    return json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')


def page(ev):
    lg, _, (cw, ch), _ = photo_paths(ev, 0)
    # Boutons d'années en haut de page : un clic descend jusqu'aux photos de l'édition (#photos-...).
    # Une année qui a plusieurs éditions (ex. les sorties nature) a un bouton par édition, avec son nom.
    per_year = {}
    for ed in ev['editions']:
        per_year[ed['year']] = per_year.get(ed['year'], 0) + 1
    order = sorted(reversed(ev['editions']), key=lambda ed: ed['year'])  # de la plus ancienne à la plus récente
    chips = ''.join('<li%s><a href="#photos-%s">%s<i aria-hidden="true">↓</i></a></li>'
                    % (' class="hot"' if ed is order[-1] else '', ed_key(ed),
                       ('%s %s' % (e(ed['name']), ed['year'])) if per_year[ed['year']] > 1 else ed['year'])
                    for ed in order)
    facts = '\n        '.join('<li class="fact rv"><span class="fact-ic" aria-hidden="true">%s</span><span class="fact-tx"><span class="k">%s</span><span class="v">%s</span></span></li>' % (ic, t(k), t(v)) for ic, k, v in ev['facts'])
    eds = []
    for ed in ev['editions']:
        head = ed.get('name')
        h2 = ('%s · %s' % (e(head), ed['year'])) if head else '<span data-lang="fr">Édition %s</span><span data-lang="en">%s edition</span>' % (ed['year'], ed['year'])
        texts = ''.join('<p class="ed-text">%s</p>' % t(p) for p in ed['text'])
        prog = ''
        if ed.get('prog'):
            prog = ('<div class="rv"><p class="prog-t">%s</p><ol class="prog">%s</ol></div>'
                    % (t({'fr': 'Programme', 'en': 'Programme'}), ''.join('<li><b>%s</b><span>%s</span></li>' % (e(h), t(x)) for h, x in ed['prog'])))
        n = len(ed['photos'])
        if head:
            label = t({'fr': 'Les photos · %s %s' % (head, ed['year']), 'en': 'Photos · %s %s' % (head, ed['year'])})
        else:
            label = t({'fr': 'Les photos de l’édition %s' % ed['year'], 'en': 'Photos from the %s edition' % ed['year']})
        label = '<span aria-hidden="true">📸</span> %s <small>%d photo%s</small>' % (label, n, 's' if n > 1 else '')
        eds.append('''    <article class="edition wrap" id="edition-%s">
      <header class="ed-head rv">
        <span class="ed-year" aria-hidden="true">%s</span>
        <div>
          <h2>%s</h2>
          <p class="ed-when"><span>📅 %s</span><span>📍 %s</span></p>
        </div>
      </header>
      <div class="ed-body">
        <div class="rv">%s</div>
        %s
      </div>
      <h3 class="ph-label" id="photos-%s">%s</h3>
      <div class="gallery">
        %s
      </div>
    </article>''' % (ed_key(ed), ed['year'], h2, t(ed['date']), t(ed['place']), texts, prog, ed_key(ed), label, gallery(ev, ed['photos'])))
    others = []
    for o in EVENTS:
        if o is ev:
            continue
        _, osm, _, (ow, oh) = photo_paths(o, 0)
        others.append('<a class="card rv" href="../%s/"><img src="../../%s" width="%d" height="%d" loading="lazy" decoding="async" alt=""><span><small>%s</small><b>%s</b><i>%s →</i></span></a>'
                      % (o['slug'], osm, ow, oh, t(o['kicker']), t(o['title']), t({'fr': 'Découvrir', 'en': 'Discover'})))
    title_fr = fr(ev['title'])
    doc = '''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<!-- Page générée par tools/build-events.py : modifiez les textes là-bas, pas ici. Politique de sécurité : seuls les fichiers du site sont autorisés. -->
<meta http-equiv="Content-Security-Policy" content="%(csp)s">
<meta name="referrer" content="strict-origin">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%(title)s · %(sub)s | Hope Buds Club</title>
<meta name="description" content="%(seo)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Hope Buds Club">
<meta property="og:title" content="%(title)s · Hope Buds Club">
<meta property="og:description" content="%(teaser)s">
<meta property="og:url" content="%(url)s">
<meta property="og:image" content="%(ogimg)s">
<meta property="og:locale" content="fr_DZ">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10282a">
<link rel="icon" href="../../img/app/favicon-48.png" type="image/png" sizes="48x48">
<link rel="manifest" href="../../manifest.webmanifest">
<link rel="apple-touch-icon" href="../../img/app/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="HBC">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="preload" href="../../fonts/hankengrotesk-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../../fonts/fonts.css">
<link rel="stylesheet" href="../evenements.css?v=%(v)s">
<script src="../../theme.js?v=20261113"></script>
<script type="application/ld+json">
%(ld)s
</script>
</head>
<body data-accent="%(accent)s">
<a class="skip" href="#contenu"><span data-lang="fr">Aller au contenu</span><span data-lang="en">Skip to content</span></a>
<header class="nav">
  <div class="wrap">
    <a class="brand" href="../../" data-aria-fr="Hope Buds Club, page d’accueil" data-aria-en="Hope Buds Club, home page" aria-label="Hope Buds Club, page d’accueil">
      <img src="../../img/logo.webp" alt="" width="42" height="42">
      <span><b>Hope Buds Club</b><small>%(uni)s</small></span>
    </a>
    <div class="nav-right">
      <a class="nav-link" href="../../#evenements">%(allev)s</a>
      <button class="lang-btn" type="button" data-lang-toggle aria-label="Switch to English"><span data-l="fr">FR</span><span data-l="en">EN</span></button>
      <button class="theme-btn" id="themeBtn" type="button" aria-label="Passer en mode sombre">%(svg)s</button>
    </div>
  </div>
</header>
<main id="contenu">
  <section class="hero">
    <img class="hero-img" src="../../%(cover)s" width="%(cw)d" height="%(ch)d" fetchpriority="high" decoding="async" alt="%(calt)s" data-alt-fr="%(calt)s" data-alt-en="%(calten)s">
    <div class="wrap hero-in">
      <a class="back" href="../../#evenements">← %(allev)s</a><br>
      <span class="eyebrow">%(kicker)s</span>
      <h1>%(h1)s</h1>
      <p class="hero-sub">%(subt)s</p>
      <ul class="chips" data-aria-fr="Voir les photos d’une édition" data-aria-en="See the photos of an edition" aria-label="Voir les photos d’une édition">%(chips)s</ul>
    </div>
    <span class="hero-line" aria-hidden="true"></span>
  </section>
  <section class="intro wrap">
    <div class="rv">
      <p class="lead">%(lead)s</p>
      <p class="lead-2">%(lead2)s</p>
    </div>
    <ul class="facts">
        %(facts)s
    </ul>
  </section>
  <section class="editions" aria-label="Éditions">
%(eds)s
  </section>
  <section class="more">
    <div class="wrap">
      <span class="eyebrow">%(moreeye)s</span>
      <h2 class="rv">%(moreh2)s</h2>
      <div class="cards">
        %(others)s
      </div>
    </div>
  </section>
  <section class="cta wrap">
    <span class="eyebrow">%(ctaeye)s</span>
    <h2 class="rv">%(ctah2)s</h2>
    <p>%(ctap)s</p>
    <div class="btns">
      <a class="btn btn-main" href="https://www.instagram.com/hopebudsclub/" target="_blank" rel="noopener noreferrer">%(insta)s ↗</a>
      <a class="btn btn-ghost" href="../../">%(home)s</a>
    </div>
  </section>
</main>
<footer class="foot">
  <div class="wrap">
    <a class="foot-brand" href="../../"><img src="../../img/logo.webp" alt="" width="54" height="54"><span><b>Hope Buds Club</b><small>%(uni)s</small></span></a>
    <nav aria-label="Liens">
      <a href="../../">%(home)s</a>
      <a href="../../#evenements">%(allev)s</a>
      <a href="https://www.instagram.com/hopebudsclub/" target="_blank" rel="noopener noreferrer">Instagram</a>
      <a href="https://www.facebook.com/HopeBudsClub" target="_blank" rel="noopener noreferrer">Facebook</a>
      <a href="https://www.tiktok.com/@hopebudsclub" target="_blank" rel="noopener noreferrer">TikTok</a>
    </nav>
    <p class="foot-copy">© <span id="yr">2026</span> Hope Buds Club · %(uni)s · %(rights)s</p>
  </div>
</footer>
<dialog class="lb" id="lb" data-aria-fr="Visionneuse de photos" data-aria-en="Photo viewer" aria-label="Visionneuse de photos">
  <div class="lb-top"><span class="lb-count" id="lbCount"></span><button class="lb-btn lb-close" type="button" aria-label="Fermer">✕</button></div>
  <div class="lb-stage">
    <button class="lb-btn lb-prev" type="button" aria-label="Photo précédente">←</button>
    <img id="lbImg" alt="">
    <button class="lb-btn lb-next" type="button" aria-label="Photo suivante">→</button>
  </div>
  <p class="lb-cap" id="lbCap" aria-live="polite"></p>
</dialog>
<script src="../evenement.js?v=%(v)s"></script>
</body>
</html>
''' % {
        'csp': CSP, 'title': e(title_fr), 'sub': e(ev['sub']['fr']), 'seo': e(ev['seo']), 'url': SITE + 'evenements/%s/' % ev['slug'],
        'teaser': e(ev['teaser']['fr']), 'ogimg': SITE + lg, 'v': VERSION, 'ld': jsonld(ev), 'accent': ev['accent'],
        'uni': t({'fr': 'Université d’Alger 1', 'en': 'University of Algiers 1'}),
        'allev': t({'fr': 'Tous nos événements', 'en': 'All our events'}), 'svg': THEME_SVG,
        'cover': lg, 'cw': cw, 'ch': ch, 'calt': e(ev['photos'][0][1]), 'calten': e(ev['photos'][0][0]),
        'kicker': t(ev['kicker']), 'h1': t(ev['title']), 'subt': t(ev['sub']), 'chips': chips,
        'lead': t(ev['lead']), 'lead2': t(ev['lead2']), 'facts': facts, 'eds': '\n'.join(eds),
        'moreeye': t({'fr': 'À découvrir aussi', 'en': 'Also worth discovering'}),
        'moreh2': '<span data-lang="fr">Nos autres <em>grands événements</em></span><span data-lang="en">Our other <em>big events</em></span>',
        'others': '\n        '.join(others),
        'ctaeye': t({'fr': 'La suite', 'en': 'What’s next'}),
        'ctah2': '<span data-lang="fr">Ne manquez pas <em>la prochaine édition</em></span><span data-lang="en">Don’t miss <em>the next edition</em></span>',
        'ctap': t({'fr': 'Dates, coulisses et nouvelles photos : tout est d’abord annoncé sur l’Instagram du club.',
                   'en': 'Dates, behind-the-scenes and new photos: everything is announced first on the club’s Instagram.'}),
        'insta': t({'fr': 'Suivre le club sur Instagram', 'en': 'Follow the club on Instagram'}),
        'home': t({'fr': 'Retour à l’accueil', 'en': 'Back to home'}),
        'rights': t({'fr': 'Tous droits réservés', 'en': 'All rights reserved'}),
    }
    return doc


def home_cards():
    """Cards of the home page section (between the EVENTS markers of index.html), English in the HTML, French in app.js."""
    out = []
    for i, ev in enumerate(EVENTS):
        lg, sm, (lw, lh), (sw, sh) = photo_paths(ev, 0)
        years = sorted({ed['year'] for ed in ev['editions']})
        title = ev['title'] if isinstance(ev['title'], str) else ev['title']['en']
        title_i18n = '' if isinstance(ev['title'], str) else ' data-i18n="ev.t.%s"' % ev['slug']
        out.append('''      <a class="evt%s" href="evenements/%s/">
        <img src="%s" srcset="%s %dw, %s %dw" sizes="%s" width="%d" height="%d" loading="lazy" decoding="async" alt="">
        <span class="evt-body">
          <span class="evt-kick" data-i18n="ev.k.%s">%s</span>
          <b class="evt-title"%s>%s</b>
          <span class="evt-sub" data-i18n="ev.s.%s">%s</span>
          <span class="evt-foot"><span class="evt-years">%s</span><span class="evt-go" data-i18n="ev.go">See the event</span></span>
        </span>
      </a>''' % (' evt-big' if i == 0 else '', ev['slug'], sm, sm, sw, lg, lw, '(min-width:900px) 66vw, 100vw' if i == 0 else '(min-width:900px) 33vw, 100vw',
                 sw, sh, ev['slug'], e(ev['kicker']['en']), title_i18n, e(title), ev['slug'], e(ev['teaser']['en']), ' · '.join(years)))
    return '\n'.join(out)


def fr_keys():
    keys = {}
    for ev in EVENTS:
        keys['ev.k.' + ev['slug']] = ev['kicker']['fr']
        keys['ev.s.' + ev['slug']] = ev['teaser']['fr']
        if not isinstance(ev['title'], str):
            keys['ev.t.' + ev['slug']] = ev['title']['fr']
    return keys


if __name__ == '__main__':
    for ev in EVENTS:
        assert len(ev['photos']) == len(os.listdir(os.path.join(ROOT, 'img', 'evenements', ev['slug']))) // 2, ev['slug']
        out = os.path.join(ROOT, 'evenements', ev['slug'], 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(page(ev))
        print('page', ev['slug'])
    idx = os.path.join(ROOT, 'index.html')
    with open(idx, encoding='utf-8', newline='') as f:
        s = f.read()
    a, b = '<!-- EVENTS:START (cartes générées par tools/build-events.py) -->', '<!-- EVENTS:END -->'
    if a in s and b in s:
        s = s[:s.index(a) + len(a)] + '\n' + home_cards() + '\n      ' + s[s.index(b):]
        with open(idx, 'w', encoding='utf-8', newline='') as f:
            f.write(s)
        print('index.html : cartes mises à jour')
    else:
        print('index.html : marqueurs EVENTS absents, cartes non écrites')
    print(json.dumps(fr_keys(), ensure_ascii=False, indent=1))
