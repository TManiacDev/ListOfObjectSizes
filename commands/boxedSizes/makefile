LOCALES := en de
DOMAIN_NAME := boxedSizes
ME_FILES := entry.py
POT_FILE := resources/locales/$(DOMAIN_NAME).pot
PO_FILES := $(foreach loc,$(LOCALES),resources/locales/$(loc)/LC_MESSAGES/$(DOMAIN_NAME).po)
MO_FILES := $(PO_FILES:.po=.mo)

# create and update the mo file
%.mo: %.po
	msgfmt -o $@ $^

all: $(MO_FILES)
# creates the mo files with the target above
# create or update the pot file


$(DOMAIN_NAME).pot:
	xgettext -d $(DOMAIN_NAME) -o resources/locales/$(DOMAIN_NAME).pot $(ME_FILES) --from-code UTF-8

# update the po file after change in the source
%.po: $(DOMAIN_NAME).pot
	msgmerge -U $@ resources/locales/$^

update_po: $(DOMAIN_NAME).pot $(PO_FILES)
# we need this:
#	msgmerge -U resources/locales/en/LC_MESSAGES/$(DOMAIN_NAME).po resources/locales/$(DOMAIN_NAME).pot
#	msgmerge -U resources/locales/de/LC_MESSAGES/$(DOMAIN_NAME).po resources/locales/$(DOMAIN_NAME).pot
 

init: $(DOMAIN_NAME).pot
# how to create a link from en_us to en-directory and so on ?
	msginit -l en_US.UTF-8 -o resources/locales/en/LC_MESSAGES/$(DOMAIN_NAME).po -i resources/locales/$^ --no-translator
	msginit -l de_DE.UTF-8 -o resources/locales/de/LC_MESSAGES/$(DOMAIN_NAME).po -i resources/locales/$^ --no-translator


clean:
# this works on linux only
	rm .f resources/locales/*/*/*.mo

.PHONY: all update_po clean