#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jul  6 17:45:34 2020

@author: Paolo Cozzi <paolo.cozzi@ibba.cnr.it>
"""

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.reverse import reverse as api_reverse

from ..models import DADISLink, Organism, Species2CommonName

User = get_user_model()


class DADISLinkTestCase(APITestCase):
    def setUp(self):
        user = User.objects.create(username="test", email="test")
        user.set_password("password")
        user.save()

        self.client.login(username="test", password="password")

    def test_create_dadis(self):
        url = api_reverse("backend:dadis_link")

        data = {
            "species": {
                "scientific_name": "Bos taurus",
                "common_name": "Cattle"
            },
            "supplied_breed": "Asturiana de los Valles",
            "country": "Spain",
            "iso3": "ESP",
            "dadis_url": (
                "https://dadis-breed-4eff5.firebaseapp.com/?country=ESP"
                "&specie=Cattle&breed=Asturiana%20de%20los%20Valles"
                "&callback=allbreeds")
        }
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DADISLink.objects.count(), 1)


class BrowsableDADISLinkTestCase(APITestCase):
    fixtures = ["backend/organism"]

    def test_browsable_dadis_link(self):
        species = Species2CommonName.objects.get(
            scientific_name="Ovis aries", common_name="Sheep")
        link = DADISLink.objects.create(
            species=species, supplied_breed="Schoonebeek heath",
            country="Netherlands", iso3="NLD",
            most_common_name="Schoonebeeker Heideschaap")
        organism = Organism.objects.get()
        organism.dadis = link
        organism.save(update_fields=["dadis"])

        url = api_reverse("backend:dadis_link-detail", args=[link.pk])
        self.assertEqual(self.client.get(url).json()['dadis_url'],
                         link.dadis_url)

        for endpoint in (
                url, api_reverse("backend:dadis_link"),
                api_reverse("backend:organismindex"),
                api_reverse("backend:organismdetail", args=[organism.pk])):
            with self.subTest(endpoint=endpoint):
                response = self.client.get(endpoint, HTTP_ACCEPT="text/html")
                self.assertContains(
                    response,
                    'href="https://dadis-breed-datasheet-ws.firebaseapp.com/'
                    '?country=NLD&amp;specie=Sheep&amp;breed='
                    'Schoonebeeker%20Heideschaap"')

    def test_browsable_custom_links(self):
        species = Species2CommonName.objects.get(
            scientific_name="Bos taurus", common_name="Cattle")
        for host, breed in (
                ("dadis-breed-4eff5.firebaseapp.com", "A%2BB%20C%2520"),
                ("example.org", "A%2BB")):
            DADISLink.objects.create(
                species=species, supplied_breed=host, country="Spain",
                iso3="ESP", is_custom=True,
                dadis_url=f"https://{host}/?breed={breed}")

        url = api_reverse("backend:dadis_link")
        response = self.client.get(url, HTTP_ACCEPT="text/html")
        self.assertContains(
            response,
            'href="https://dadis-breed-datasheet-ws.firebaseapp.com/'
            '?breed=A%2BB%20C%2520"')
        self.assertContains(
            response, 'href="https://example.org/?breed=A%2BB"')
