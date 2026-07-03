package ConfigMaster::Device;

use strict;
use warnings;

sub new {
    my ($class, $entry) = @_;
    return bless {
        name     => $entry->{name},
        host     => $entry->{host},
        type     => $entry->{type},
        group    => $entry->{group},
        template => $entry->{template},
        vars     => $entry->{vars} // {},
    }, $class;
}

sub name     { return $_[0]->{name} }
sub host     { return $_[0]->{host} }
sub type     { return $_[0]->{type} }
sub group    { return $_[0]->{group} }
sub template { return $_[0]->{template} }
sub vars     { return $_[0]->{vars} }

1;
